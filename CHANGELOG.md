# Changelog

What changed for someone using the plugin, newest first. A Claude Code session keeps the version it started with, so start a new session after installing an update.

## Unreleased

- A review waits for GitHub's search limit to reset rather than lose similar repos to a refused search, and answers a search made in the last 24 hours from `gh`'s cache, so a re-run the same day searches less. The Similar repos panel is dated by its oldest search.

## 0.13.0 (2026-12-07)

- Traffic history shows clones without CI only for the days a snapshot counted CI jobs, as "40 of 60" where those days hold fewer than all of a repo's clones. The next `traffic` run updates an existing page.
- Triage no longer takes a repo GitHub lists with a size of 0 as empty, since GitHub gives that size to repos that hold commits too, such as an organisation's `.github` repo holding only its profile README. It checks with git that the repo has no commits before calling it a clear delete, and sends one git can't read to review.

## 0.12.0 (2026-11-29)

- The Traffic history page folds its list of snapshots away, under a line that says how many there are; open it to see each one. The next `traffic` run brings an existing page up to date.

## 0.11.1 (2026-11-29)

- `person` marks a coding agent, such as Claude or Copilot, that commits under its own name, and counts its commits to whoever landed or merged them, so an agent is never named as a repo's maintainer. The reply says how many commits an agent authored.
- The zip attached to a GitHub release no longer holds a Python bytecode cache (`skills/traffic/__pycache__`) left by the tests that run before it's built. The zips first attached to 0.10.0 and 0.11.0 carried one, which did nothing; both have been replaced.

## 0.11.0 (2026-11-29)

- `person` says who a GitHub user is and whether they're worth following, for any login you name, such as the owner of a library you depend on. It reads their public profile and repos, names the project each fork continues, and checks who maintains the repos the account is known for, from the commits and who merged the recent pull requests, since a repo under one account can be kept up by someone else. The verdict gives its reason, and says when watching one repo's releases would serve you better than following, or who to follow instead when someone else maintains the repo. `field:OWNER/REPO` or `field:"words"` also judges whether their work is in your field. It follows, stars and watches no one.
- The Traffic history page shows clones without CI beside the total, since GitHub counts each Actions job that checks a repo out as a clone, and charts the downloads of your releases' files between snapshots. Each repo's row gains both columns. These reads count against GitHub's rate limit, and the snapshot reports how many calls it made. Snapshots saved before this chart as they did.

## 0.10.0 (2026-11-29)

- In Claude Code you can install the plugin from this repo's own marketplace, with `claude plugin marketplace add tcrossland/github-curator` and `claude plugin install github-curator@github-curator`. It installs the latest release, not unreleased work.
- A portfolio run doesn't hand its repos to subagents to review side by side, so each scorecard's time and request counts are its own.
- `traffic` takes `orgs:ORG,ORG` to save the traffic of those organisations' public repos too, on the same Traffic history page. GitHub serves an organisation's traffic only to people who can push to its repos, and on claude.ai only once the Claude GitHub App is installed on the organisation; a repo it can't read is listed with the reason. Once the page holds more than one owner's repos it names each as `owner/name`. `traffic orgs:… schedule` keeps the organisations in the weekly task, and an existing task that doesn't name them is pointed out rather than replaced.
- Before publishing a repo, a review asks whether to fetch its full history and scan it for secrets, and scans only on yes. It then fetches every commit on every branch first: a shallow clone, such as the one claude.ai asks for when a repo is attached, held only the latest commit, so the scan missed a key committed and later removed, or one on another branch. A review no longer clones a private repo in full unasked. Without a yes, the secrets item stays To do and says the scan didn't run.
- Triage takes `emails:ADDRESS,ADDRESS`, the email addresses you've committed under, and also reads them from your instructions or memory. A fork's commit under one of them counts as yours whatever name it was made under, such as one from a former employer's machine. The addresses are compared in the shell and never appear on the page or in the reply; the footer says how many were used. With none given, the footer suggests `emails:` when a fork has commits that may be yours.
- When a `traffic` run on claude.ai misses repos that aren't attached, its reply says to delete the weekly task and run `traffic schedule` again in a chat. It used to say only to run `schedule` again, which stops when a task already exists.

## 0.9.0 (2026-11-24)

- `repo-review profile` reviews your own GitHub profile: whether the bio and the profile README say who you are and what you work on, whether your pins are the repos your full reviews say to feature, and whether every repo and link the README names is still public and live. It recommends which repos to pin and which to drop, each with its reason, from your existing scorecards and portfolio page rather than new reviews, and drafts a plain profile README and a bio of at most 160 characters for you to paste. With no reviews to rank from, it gives the `portfolio` command for the repos it would need. A re-run leaves out of the draft anything you removed after an earlier draft suggested it, and an owner your bio or company names counts as an employer, so its work isn't put on your profile unless you say so with `orgs:`. On claude.ai, where the pins come from a summary of your profile page that can leave some out, a recommended repo it doesn't name shows Check rather than Pin. It pins nothing and changes neither the bio nor the README.
- A review of a public repo you're keeping or archiving says whether GitHub's own secret scanning is on, with push protection, and lists any alert open by its number, kind and date. Before archiving it's an item on the list; for keep it shows only when scanning is off or an alert is open. GitHub offers it free on public repos but only once you turn it on, in the repo's Settings under Advanced Security. The review never turns it on or closes an alert itself.
- The portfolio and triage pages are published with their titles. A portfolio page could come out titled "__TITLE__", so the next portfolio run didn't find it to republish.

## 0.8.0 (2026-11-23)

- On claude.ai, triage and `stargazers` attach repos in whatever mode the chat is in, rather than asking you to switch to Manual mode first, which took one approval per repo. They ask for Manual mode only if Auto mode refuses an attach, and then only for that repo.
- On claude.ai, a review and `stargazers` say before they fetch a GitHub page that a prompt to approve it is coming, and that choosing Always allow for this website, when a prompt offers it, covers the rest of the chat. `stargazers` pauses between profile pages, tries a page GitHub rate-limited once more after 30 seconds, and skips a page refused twice rather than stop, stopping only after three in a row; it says when the fetch wasn't approved.
- When a review can't read your pins at all, it goes without them rather than take an older scorecard's list, and the Pinned step before featuring shows Check rather than To do.
- Getting started counts a table of the project's stages, with earlier ones done and the current one under way, as saying the project's status.
- Facts no longer flags a repo for links the session can't open, such as other repos on claude.ai; the finding says which links weren't checked. A link the site itself answers with a 404 still counts against it.
- The README says which model to pick: Opus 5.5 for a review you'll act on, with Sonnet 5.5 making most of the same calls at about half the usage.
- On claude.ai, where the pins come from a summary of your profile page that can leave some out, a repo the summary doesn't name shows as "pin unknown" rather than "not pinned now", and the feature call asks you to check your profile. The scorecard and the portfolio page list fewer than six pins read from that summary as "may be incomplete" rather than as all your pins.
- In Claude Code, where the artifact listing can stop at your 50 most recently updated artifacts, a review that finds no previous page there says in its footer that an older one may exist. `traffic` asks for the Traffic history page's link rather than start a second page, and a scheduled run that can't ask keeps the snapshot as a file instead.
- Triage writes every repo's reason and question anew on each run, taking only the forks' parents from the last triage, so a rule change since shows in its calls rather than being hidden behind last run's words.
- Triage counts only other people's stars: a repo you starred yourself shows it ("3 stars, one yours"), and your own star no longer counts as interest in its reasons or keeps a fork from a clear delete. It reads your stars once, at one call per 100 repos you've starred. On claude.ai, where that list may be refused, a single star it can't place says "possibly yours" and keeps the repo from a clear delete.
- Getting started asks whether the page says the project's status, maintained, experimental or finished, and is flagged when nothing says it, with a fix that adds the line for you to confirm. Commit dates and version numbers don't count, and an archived repo's banner does. Tone for `for:users` no longer asks the same thing. The quick review leaves it out.
- `repo-review` takes `for:users` or `for:researchers` in a full review or a portfolio, to judge a repo for people deciding whether to depend on it, or for others in its field, rather than for potential employers and collaborators, still the default. It changes what Tone, Jargon and Evidence look for: for users, what it's for, what it supports and where to get help, with the field's standard terms taken as known; for researchers, how it relates to earlier work and how to cite it, with every result reproducible. The scorecard says which readers a review used, and a re-run's reply names a change of readers first.
- A review's Contributors list counts the people named as co-authors in commits' `Co-authored-by` trailers, as GitHub's own Contributors sidebar does, and Tone's check on credit counts their work as shared. Coding assistants such as Claude and Copilot, and bots, are left out.
- Tone's check on credit says when it applies: the README claims something as yours, in the first person or under your name, and someone else's commits made a share of it. Tone is then flagged every time, never passed or failed for credit alone, where runs on the same repo had sometimes left it unflagged.

## 0.7.0 (2026-11-22)

- `repo-review overview` is now `repo-review portfolio`, after the page it publishes, since it's the costliest mode: a full review of every repo, then a ranking. `overview` still runs it. Triage's and the quick review's `next` commands use the new name.
- `repo-review` takes a repo as `OWNER/REPO` as well as its URL, as `stargazers` and `forks` already did, in every mode.
- `repo-review`'s hint in Claude Code's autocomplete says what each mode is for: quick is a glance, triage sorts by action, portfolio reviews each in full.
- `contributions` takes the organisations to count as yours with `orgs:ORG`, since `own` means repos that aren't forks in `triage own`. `own:ORG` still works.
- Three of the seven questions have labels that say what they check: Defensible is now Evidence, Context is Jargon and Way in is Getting started. The questions themselves are unchanged, and a re-run compares with a scorecard that has the old labels question by question.
- `repo-review` with no arguments asks what to review: the repo in the current folder, when it's in a git clone, a quick review of all your repos, or a triage. When no one can answer, as in a scheduled task, it runs the quick review.
- A review prints one line as each step starts, such as `Questions (4 of 7)`, and a portfolio run one as each repo starts, such as `Repo 3 of 10: OWNER/REPO`, so a long run shows where it is.
- A review's timings are more often true to each step: Timing now says which work belongs to each step, where runs had put some of it before the step's line.
- On claude.ai a review no longer asks GitHub for a similar repo's own page, which was refused for every repo not attached to the chat; the search results already hold what the Similar repos panel shows.
- A portfolio run of more than 10 repos says first what it will take, at about five minutes a repo and on claude.ai one approval each, and offers a quick review of them or a full review of the first 10 instead. A triage on claude.ai says how long attaching its repos will take as well as how many approvals.
- On the quick review and triage pages, each repo with a fail or flag, or marked for review, has its own review command with a copy button, so you can pick which to review in full rather than take the page's `next` command for ten.
- A re-run's reply starts with what changed since the last run, such as `Since 2026-11-21: Hook fail → pass; action archive → keep`, printed by the same script as the counts from this run's page and the last one's.

## 0.6.0 (2026-11-22)

- A new mode, `repo-review quick`, gives an at-a-glance review of your repos, or of the ones you name: Hook, Findable and Way in for each, from GitHub's search and each README alone, with a likely action and the most important fix, on one page titled "Quick review". It takes seconds a repo where a full review takes minutes, and its calls are provisional. It leaves out forks, archived repos and your profile README repo unless you name them, and ends with the command for a full review of the repos that need one.
- A review's Similar repos panel says how each similar repo relates to yours, rather than describing it in one line or judging it: whether it does the same job, what yours adds, whether it's maintained, the search words it's found by that yours lacks, one thing worth borrowing, and whether your README should name it.
- A review of a repo no one else has starred says so in both Stargazers lists, in the same words every time: "None: no stargazers besides you".
- Before suggesting a history written in the first person, a review checks who made a repo's commits from its Contributors list, which covers the whole history, rather than from its own shallow copy of the repo.
- A review that recommends making a repo private, or deleting it, no longer ties its most important fix to a question number. For a repo that's already private, make-private means leaving it private for good, and keep means it stays private only until it's ready to publish.
- `repo-review` given several repo URLs and no mode asks whether you want a quick review of them all or an overview, rather than reviewing each in full on its own. When no one can answer, as in a scheduled task, it runs the quick review.
- The README has a diagram of how `repo-review`'s modes hand on to each other, and which skills feed a scorecard's Outcomes panel.

## 0.5.0 (2026-11-21)

- A scorecard shows the fix prompt straight after the questions' strip, before the Outcomes panel and Similar repos. Those two, the changes since the last check, the recommendation's signals and its before-lists start closed, each with a summary of what's inside, such as how many items are to do. Triage's changes since the last triage start closed too.

## 0.4.0 (2026-11-21)

- The README's Try it section links to the latest release, where the zip is.
- A review that suggests a repo description keeps it to 350 characters, the most GitHub accepts, and writes a shorter one rather than copying a longer description from the manifest.
- The plugin's description is shorter, to fit GitHub's limit of 350 characters for a repo's description, so the repo can use the same words.
- The README opens with what the plugin decides and what sets it apart, and lists `repo-review`'s modes one to a line.
- The README says what a claude.ai chat can't do yet that Claude Code can, and that the no-changes promise is a rule in the skills' instructions.
- The README explains what a Claude plugin, a skill and an artifact are where they first appear.
- The README has a Try it section: what the plugin needs, where to get it and a first command, with what comes back.
- The README's install section is for people installing the plugin: the release routine and the notes on test builds moved to the repo's notes for working on it.
- A new skill, `forks`, lists the forks of one of your repos that hold commits of their own, on any branch, with what those commits change and who made them, and picks out the ones worth a look. It reads only forks pushed to after they were made, the 30 most recent unless you add `all`. A public repo's review lists them in its Outcomes panel as "Forks with commits".
- A new skill, `traffic`, saves the views, clones, stars and top referrers of every public repo you own to a page titled "Traffic history", one snapshot at a time, and charts them across snapshots, so they outlast GitHub's 14 days. `schedule` sets up a weekly task that saves the next ones. A public repo's review links to the page from its Outcomes panel.
- In Claude Code, the commands that read a fork's commits and a README's opening work as written: Claude Code put the skill's arguments in place of awk's `$0`, `$1` and `$2`, so triage's README listing broke, and an overview given repo URLs would have broken the fork commands too. The README listing also no longer prints errors in zsh, and the fork commands no longer fail there for every fork: zsh read part of the parent's branch name as a modifier.
- A fork's commits beyond its parent are counted on every branch of the fork, against every branch and tag of the parent, not on its default branch alone, and the review and triage name any other branch that holds your commits. Before, a fork whose only work of yours was on a branch such as `develop` could be marked clear to delete.
- In Claude Code, the review and triage clone private repos with `gh`'s login, since `git` alone can't answer its prompt for a password there.

## 0.3.0 (2026-11-21)

- The review's Outcomes panel shows the other people in a repo: everyone else with commits, by login or by the name on their commits (never an email address), and the open issues and pull requests other people opened, each with its age and whether you've replied.
- Tone is flagged when the README presents shared work as yours alone, and the fix credits the others by name. Way in is flagged when the README doesn't say whether the repo wants contributions while someone's issue waits, or asks for issues that are turned off, or invites pull requests on an archived repo.
- For keep and archive, the fix prompt drafts a reply to each issue or pull request waiting on you, for you to post. The review never posts it.
- The overview has a copy button on each repo that has something to fix, copying the fix prompt from that repo's scorecard, so you can act on the overview without opening each scorecard. Each prompt is for a Claude Code session in its own repo.
- Before publishing, the review scans the repo's full history for keys, tokens and passwords with betterleaks (version 1 or 2), on every branch, and lists each finding with its commit, file and line, never the secret itself. betterleaks isn't installed on your computer for you (`brew install betterleaks`); without it, the review says the scan didn't run and leaves the item to do. On claude.ai, whose session has no betterleaks, the review fetches release 1.10.1 into the session's own VM and runs it only if it matches the release's checksums.
- A new skill, `contributions`, lists your merged pull requests to repos you don't own: those to your own organisations counted, those to employers you name with `employers:` listed apart, and those to other people's projects one row per repo with its stars, dates and what you did. Pull requests to private repos are counted, never named. On claude.ai, where your organisations can't be read, it says which owners it counted as yours and that the private count may be short.
- Triage and the review read GitHub in ways that also work in a claude.ai chat, where most of GitHub's API is refused for repos not attached to the chat. A fork's commits beyond its parent come from git rather than GitHub's compare, which claude.ai refuses between a fork and its parent, and which listed at most 250. READMEs, in triage and for similar repos, come from a clone of the README alone.
- Triage records each fork's parent on its page and reads it from there next time. On claude.ai it attaches only the repos it can't do without, the private repos and the forks whose parent it doesn't know, asking once and asking you to switch the chat to Manual mode first, so each attach waits for your approval. Manual mode asks for each repo, so when a first triage would need more than 10 approvals it suggests running that one from Claude Code. A repo it can't attach goes to review. An organisation's triage on claude.ai says to run it from Claude Code.
- Triage finds your pull requests to the forks' parents in one search rather than one per fork, so an account with many forks no longer runs into GitHub's search limit.
- On claude.ai, `stargazers` reads each stargazer's profile page instead of the API, which is refused there, and says where it read it. When no profile can be read, it and the review's Stargazers lists say "Not available" with the reason, rather than that none are in the same field.

## 0.2.14 (2026-11-20)

- `repo-review` says what to use in Claude Code in place of each claude.ai tool, and saves the page as a file when there's no artifact tool to publish it with.
- Step 1 says where GraphQL works for reading the profile's pins, rather than calling it unavailable and then using it.
- The review's JSON starts in Step 4, with the questions the quote checker reads, and its timings count that writing in Step 4's row.

## 0.2.13 (2026-11-20)

- A single review loads less: the overview and triage steps are in files of their own, read only in those modes, so the review's instructions are about a fifth shorter.
- The quote checker ships as a file, `verify_run.py`, and is run as written rather than retyped from the instructions.

## 0.2.12 (2026-11-20)

- `stargazers` finds a stargazer's three most-starred repos, and their organisation's, among all of them. Before, it looked only at the first 100, so for someone with more it could miss their best-known work.

## 0.2.11 (2026-11-20)

- The README that comes with the plugin no longer links to notes that aren't in it.

## 0.2.10 (2026-11-20)

- Timings split a run's time between its steps more truly: each step's time is logged on its own as soon as the step ends. Before, the work of the next step could be counted to the one before it.

## 0.2.9 (2026-11-20)

- Timings give an API call count on more rows. GitHub's rate limit can give slightly different reset times, or now and then a stray count, within one hour, and each blanked the count on rows where GitHub's hourly window hadn't reset. Now only a stray count's two rows go without.

## 0.2.8 (2026-11-20)

- A review's Timings know that GitHub doesn't count traffic requests, so the Outcomes row's API calls leave out its four requests for views, clones, referrers and pages, and a run says so rather than guessing.

## 0.2.7 (2026-11-20)

- An overview reviews its repos one at a time, so each scorecard's Timings and the overview's time per repo are that repo's own. Before, reviews could run side by side, and their times and API calls ran together.

## 0.2.6 (2026-11-20)

- The reply to a review or an overview takes its pass, fail and flagged counts from the page's own data, so the reply and the page always agree. Before, they were counted by hand and could differ.

## 0.2.5 (2026-11-19)

- Every scorecard, overview and triage page has a Timings section at its foot: how long each step took and how many GitHub API calls it made, with totals. It's closed until opened.

## 0.2.4 (2026-11-19)

- `repo-review triage org:NAME` triages an organisation's repos, more strictly than your own, on a page of its own.
- `no-publish` in any `repo-review` mode saves each page as a file instead of publishing it.
- `stargazers` with no repo covers every public repo of yours that has stars. `since:YYYY-MM-DD` keeps only recent stars, and `all` reads every stargazer, not only the 30 most recent.
- Both skills show their arguments in Claude Code's autocomplete.

## 0.2.3 (2026-11-19)

- `stargazers` no longer mistakes someone else's public repo for a private one. GitHub lists stargazers only to a repo's owner, so for another owner's repo it now says the list is hidden and gives the public star count. The review's Outcomes panel shows the same gap.

## 0.2.2 (2026-11-19)

- The fix prompt follows the repo's own rules and your instructions on branches. Without either, a public repo, or one others commit to, still gets a branch and a pull request, and a private repo only you commit to gets unpushed commits on the current branch.

## 0.2.1 (2026-11-19)

- Way in fails a repo with no licence file, one whose README or manifest names a licence no file holds, and one whose licence still has a template's placeholder copyright line.
- Featuring now needs a licence. Archiving and publishing need a known source, with terms that allow redistribution, for any third-party data or model files.
- Triage marks your own repos that have no licence.

## 0.2.0 (2026-11-19)

- First release: `repo-review`, with its `overview` and `triage` modes, and `stargazers`.
