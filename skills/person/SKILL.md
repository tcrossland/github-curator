---
name: "person"
description: "Say who a GitHub user is, what they maintain, and whether they're worth following, for any login the user names. Use when the user asks who someone on GitHub is, or whether to follow them, such as the owner of a library they depend on."
argument-hint: "LOGIN | https://github.com/LOGIN [field:OWNER/REPO | field:\"words\"]"
---

# Person

Find out who a GitHub account belongs to, what its repos are, whether its owner actually maintains the ones it's known for, and whether following them is worth it. Following someone shows their public activity on the user's dashboard; when what they're known for is one repo, watching that repo's releases may serve the user better, and when someone else maintains it, that person is the one to follow.

The arguments are a login or a profile URL (`https://github.com/LOGIN`; take the login from its path), and one optional keyword:
- `field:OWNER/REPO`: judge whether the person's work is in the same field as that repo, as `stargazers` judges a stargazer against the repo they starred. Read its description and topics with `gh api 'search/repositories?q=repo:OWNER/REPO+fork:true' --jq '.items[0] | {full_name, description, topics}'`.
- `field:"words"`: the same, against a field the user names in a few words.

Without `field:`, say what field the person works in, from their repos, and judge no relevance.

Work in the scratchpad, or a working folder of your own.

## Rules

- Use only what GitHub shows publicly, through `gh api` and git, or on claude.ai the profile and repo pages as the steps say. Don't search the web or other sites for the person, and don't record email addresses.
- Never follow, star, watch, message or open an issue for anyone: that's the user's call. If the user asks for one of these, do it only for the people and repos they name.
- Say what the person's profile, repos and commits show. Never say they influenced, copied or were influenced by anything, and never call a repo theirs on its owner alone: Step 3 says who maintains it.

## Step 1: read the profile

Run Step 2 of the `stargazers` skill for this one login, under its rules, with its fallback on claude.ai: the public profile, the date of the latest public activity and, for an organisation the profile names as its company, that organisation's three most-starred repos. Leave out its listing of the person's own repos: Step 2 here lists them all. Its Step 1 and Step 4 don't apply. From `gh api users/LOGIN` also keep `created_at` (the account's age) and `public_repos`; from a profile page summary they're "Not available". If the `stargazers` skill isn't available, read `gh api users/LOGIN --jq '{login, type, name, company, location, bio, followers, public_repos, created_at}'` and `gh api 'users/LOGIN/events/public?per_page=1' --jq '.[0].created_at'`, and on claude.ai, where both are refused, mark the profile "Not available: stargazers skill not loaded".

If `users/LOGIN` returns 404, stop and say in one line that no GitHub account has that login. If `type` is `Organization`, say so: the steps run the same, and the people Step 3 finds maintaining its repos are the ones to follow.

## Step 2: list the repos

List every public repo the account owns, forks included, from repository search, which answers on claude.ai too:

```sh
gh api --paginate 'search/repositories?q=user:LOGIN+fork:true&sort=stars&per_page=100' --jq '.items[] | [.stargazers_count, .full_name, .fork, .archived, .pushed_at[:10], .description // ""] | @tsv' > repos-LOGIN.tsv &&
cut -f3 repos-LOGIN.tsv | sort | uniq -c
```

Each line is a repo: its stars, name, whether it's a fork, whether it's archived, the date it was last pushed to and its description. It prints how many are forks (`true`) and how many aren't (`false`): take the reply's counts from it, not by hand. Search returns at most 1,000; with more, say so. A push date is any branch's, a bot's included, so Step 3 reads the commits behind it.

The repos the account is known for are its three most-starred, forks included, with 10 stars or more. When none has 10, say so: there's nothing for Step 3 to check, and the verdict rests on the profile and the activity.

For each fork with stars of its own (up to the five most-starred), name its parent, and whether the parent is archived:

```sh
gh api repos/OWNER/FORK --jq '[.full_name, .parent.full_name, .parent.archived, .parent.stargazers_count, .parent.pushed_at[:10]] | @tsv'
```

A fork with more stars or later pushes than an archived or quiet parent continues it: say "continues `PARENT`", never that the person wrote it. On claude.ai, `repos/OWNER/FORK` is refused for a repo that isn't attached: read the parent from the fork's page instead, `https://github.com/OWNER/FORK`, with WebFetch, asking for the "forked from" line, under the notice and waits Step 2 of `stargazers` gives for profile pages, and label it "repo page summary". If the page can't be read, say the parent is "Not available".

## Step 3: who maintains them

For each repo the account is known for, find out who maintains it now: a repo under the person's account may be kept up by someone else. Use the commits and the merged pull requests, never the owner's name alone.

In Claude Code, read the top contributors, each one's latest commit and the last ten merged pull requests, in the working folder:

```sh
r="OWNER/REPO" &&
gh api "repos/$r/contributors?per_page=100" --jq '[.[] | select(.type != "Bot") | {login, n: .contributions}] as $c | ("LOGIN" | ascii_downcase) as $me |
  $c[:5] + [$c[] | select(.login | ascii_downcase == $me)] + (if any($c[]; .login | ascii_downcase == $me) then [] else [{login: "LOGIN", n: 0}] end) |
  unique_by(.login | ascii_downcase) | sort_by(-.n) | .[] |
  [.login, .n, (if .login | test("^(claude|copilot|codex|devin|jules)$"; "i") then "agent" else "-" end)] | @tsv' |
while read -r who n kind; do
  printf '%s\t%s\t%s\t%s\n' "$who" "$n" "$(gh api "repos/$r/commits?author=$who&per_page=1" --jq '.[0].commit.author.date[:10] // "none"')" "$kind"
done
```

Each line is one of the five top contributors, or the person: their login, their commits on the default branch, the date of their latest, and `agent` when the login is a coding agent's, `-` when it isn't. The person is always listed, with 0 when they aren't among the first 100 contributors. The `author=` filter misses commits made under an email the account doesn't link, so "none" means none linked to the login, not none at all.

```sh
r="OWNER/REPO" &&
gh api "repos/$r/pulls?state=closed&sort=updated&direction=desc&per_page=50" --jq '[.[] | select(.merged_at)] | sort_by(.merged_at) | reverse | .[:10][] | .number' |
while read -r n; do
  gh api "repos/$r/pulls/$n" --jq '[.number, .merged_at[:10], .user.login, (.merged_by.login // "unknown")] | @tsv'
done &&
gh api "repos/$r/releases?per_page=1" --jq '.[] | "release\t\(.tag_name)\t\(.published_at[:10])"'
```

Each line is a merged pull request: its number, the date it was merged, who opened it and who merged it; then the latest release, if the repo publishes any. The list of pull requests doesn't say who merged them, so each is read on its own: ten calls.

On claude.ai, `repos/OWNER/REPO` is refused for a repo that isn't attached, so read the same from git instead, which needs no attaching:

```sh
d="person/REPO.git" && { [ -d "$d" ] || git clone -q --bare --filter=tree:0 "https://github.com/OWNER/REPO.git" "$d"; } &&
git -C "$d" log --no-merges --format='%an%x09%ad' --date=short HEAD |
  awk -F'\t' -v OFS='\t' -v name=1 -v date=2 '$name !~ /\[bot\]$/ {n[$name]++; if (!($name in last)) last[$name] = $date} END {for (a in n) print n[a], a, last[a], (tolower(a) ~ /^(claude|copilot|codex|devin|jules)$/ ? "agent" : "-")}' | sort -rn | head -8 &&
echo landed &&
git -C "$d" log -15 --first-parent --format='%ad%x09%an%x09%cn%x09%s' --date=short HEAD |
  awk -F'\t' -v OFS='\t' -v date=1 -v author=2 -v committer=3 -v subject=4 '{who = $committer; if (who == "GitHub") who = ($subject ~ /^Merge pull request #/) ? $author : "unknown"; if (tolower(who) ~ /^(claude|copilot|codex|devin|jules)$/) who = "unknown"; print $date, $author, who}'
```

The first lines are the authors with the most commits on the default branch: the count, the name on their commits, the date of their latest, and `agent` when the name is a coding agent's. After `landed`, each line is one of the last 15 commits on the default branch: its date, its author and who landed it, the committer, or for a merge on GitHub the merge's author. A pull request squashed on GitHub records no merger, and an agent that landed a commit isn't the one who chose to: both are "unknown". Git gives names, not logins, so match the person by their login or profile name, and say a name may stand for someone with another login. Releases are "Not available" here.

A contributor or author marked `agent` is a coding agent, such as Claude, Copilot or Codex, committing under its own name. It never maintains a repo: its commits are the work of whoever landed or merged them, so leave it out when counting who made the commits, and say in the reply how many commits an agent authored.

Then say who maintains each repo, taking the first that fits:
- **No one** when no commit has landed in the last year: say so, with the date of the latest and who made it.
- **The person** when they merged most of the pull requests merged in the last year, or, with fewer than three merged, made or landed most of the commits in it.
- **Someone else** when another login (or name) did. Name them with their commits and latest commit, and the person's latest commit there, such as "maread99 has 190 commits and merged all ten of the last merged pull requests; gerrymanoim's latest commit is from 2022-02-16". Then read that maintainer's repos with Step 2's search, to say in a clause what else they maintain.

## Step 4: the verdict

Say whether the person is worth following, in one line with the reason, from Steps 1 to 3. A repo counts as active when it had a commit in the last 90 days. Take the first that fits:
- **Worth following** when they have public activity in the last 90 days and more than one repo Step 3 found them maintaining is active: following shows that spread of work on the user's dashboard. With `field:`, it's also worth following when several of their active repos are in the field.
- **Not worth following for `OWNER/REPO`; `MAINTAINER` maintains it** when someone else maintains the account's most-starred repo. Name them as the person to follow for it, with what else they maintain, and give `/github-curator:person MAINTAINER` to check them.
- **Not worth following; watch `OWNER/REPO`'s releases instead** when one repo they maintain is active and the rest are small or quiet: following would show little beyond that repo, and watching its releases (Watch > Custom > Releases on the repo's page) gives each new version without the rest. Say whether it publishes releases, from Step 3.
- **Not worth following** otherwise: nothing they maintain is active. Say when their latest commit to it was.

With `field:`, add whether their work is in that field, as Step 3 of `stargazers` judges a stargazer: one clause from what their bio and repos show. When the profile, the repos and the commits all came back "Not available", give no verdict: say what couldn't be read.

## Step 5: reply

1. **Verdict**: the line from Step 4, starting with the login in backticks.
2. **Who**: one line from Step 1: what the profile gives of name, company, location and bio, followers, on GitHub since (the year of `created_at`), and the latest public activity, or no recent activity.
3. **Repos**: a table of the account's repos that aren't forks, most-starred first, up to ten, with stars, last push, whether archived, and the description; then the forks with stars of their own, each with its parent. Say how many more there are of each.
4. **Who maintains them**: one line per repo from Step 3, saying who maintains it and the figures behind it.

Don't offer to follow, star, watch or contact anyone unless the user asks.
