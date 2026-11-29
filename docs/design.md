# Design notes

Why the skills work the way they do. `SKILL.md` holds instructions only, because everything in it loads on every run; the reasons live here. Read this before changing a rule, so a change doesn't quietly undo one of these choices.

## Principles

### The review only recommends

No skill archives, unarchives, deletes, pins, closes an issue or pull request, changes a repo's visibility or settings, or contacts anyone. Each of those changes what other people see, loses something (stars, watchers, read-only history) or speaks for the user, so each is the user's call. Where a step is mechanical, the review hands the user the command: the triage page lists `gh repo delete OWNER/REPO` without `--yes`, so each one still asks for confirmation.

### Routes that work on claude.ai too

A claude.ai session's `gh` is bound to the repos attached to it (`docs/github-facts.md`): GraphQL, every path not scoped to an attached repo, and compare across forks are refused, while git clones any public repo and issue and repository search answer. In the 0.2.4 test runs that left triage marking no repo clear and stargazers reading no profile. The skills now take routes that work in both places where one exists, rather than one route per place, so a rule tried in Claude Code holds on claude.ai. Each skill's routes are in its own section below, triage's under Triage; the one several share, a README's opening, is here.

A README's opening comes from a clone that checks out only the README, for the exact text, which WebFetch rewords and cuts. It looks where GitHub does, `.github/`, then the top level, then `docs/`, and takes the shortest name in each, so `README.md` comes before `README.ja.md`.

The routes themselves, each with its source and date, are in `docs/github-facts.md` under "GitHub from a claude.ai session", which opens with a diagram of them. The GitHub connector isn't one of them; whether a skill should read through it on claude.ai is on the backlog.

### One list of Claude Code's tools

The steps name claude.ai's tools (`add_repo`, `list_repos`, `list_artifacts` and the rest), because claude.ai is where the GitHub access is narrowest and the steps were written around it. Claude Code has none of those names, and a run there had to guess. `SKILL.md` maps each one to what Claude Code uses in one list near the top, rather than at each step, so the steps read the same on both and the mapping can be checked in one place. Without an artifact tool the run falls back to `no-publish`, since a page saved as a file loses nothing and the reply can say so. That fallback is what a terminal session gets: Claude Code outside the desktop app has no artifact tool (`docs/github-facts.md`).

In Claude Code a page is found by its title among the Artifact tool's listing, which can stop at the 50 most recently updated artifacts with no page token to go on (`docs/github-facts.md`). On claude.ai `list_artifacts` takes a query, so it finds a page of any age. A scorecard, triage or quick page that isn't in the window goes on as a first run and says so in its footer: the cost is a second page and a lost comparison, which the footer lets the user see, and asking first would stop every review for an account with more than 50 artifacts. The Traffic history page is different: a second one would split the snapshots between two databases, and each snapshot holds 14 days GitHub won't give again. So `traffic` asks for the page's link rather than start another, and a run with no one to ask keeps the snapshot as a file instead of writing it anywhere new.

## repo-review: a single review

### How one review flows

A full review of a repo reads from five places, writes one JSON file, and builds both the page and the reply from it, so the two can't disagree. Each quote is checked against the file it names before the recommendation is made (the run's JSON starts with the questions alone for that check), and a failed check sends the question back to be rewritten.

```mermaid
---
config:
  layout: elk
---
flowchart TD
    subgraph read["Step 1: read"]
        clone["clone --depth 1<br>README, linked files, manifest, CI, licence"]
        api["gh api repos/OWNER/REPO<br>settings, tags, issues, pull requests,<br>contributors, traffic"]
        fork["bare clone with the parent's refs<br>a fork's own commits"]
        similar["repository search and README-only clones"]
        prev["the previous scorecard"]
    end
    clone --> q["Step 2: the seven questions, each with its quotes"]
    api --> q
    q --> verify{"verify_run.py<br>each file quote on its line"}
    verify -- "a quote fails" --> q
    verify -- "all hold" --> rec["Step 4: recommendation, feature call and verdict"]
    fork --> rec
    scan["full clone and betterleaks,<br>before publishing"] --> rec
    rec --> run[("RUN.json")]
    api --> out["Outcomes"] --> run
    similar --> sim["Similar repos"] --> run
    prev --> cmp["Step 3: changes since the last run"] --> run
    run --> tpl["Step 5: scorecard-template.html"] --> page["the scorecard artifact,<br>or a file with no-publish"]
    run --> counts["counts.py"] --> reply["Step 6: the three-line reply"]
```

Outcomes and Similar repos are context: they reach the page but never a status or the verdict (The seven questions, below).

### The seven questions, and what isn't scored

The seven questions judge the page as a visitor meets it, in order of importance, with Hook first. They have three statuses and no numbers: a threshold would invite gaming the score instead of fixing the page.

Each label says what it checks to someone who hasn't read the rules, so 0.7 renamed questions 4 to 6 from Defensible, Context and Way in to Evidence, Jargon and Getting started. Old scorecards keep their labels, since the page shows each question's `short` from its own data, and a re-run matches questions by order, not label.

Outcomes (stars, traffic, stargazers) and similar repos are context. They never change a status or the verdict: there's no bar a repo should reach, and a niche repo can be excellent with few stars.

A private repo is checked as it would read once public. Findable is flagged rather than failed when visibility is its only gap, because making it public is a decision, not a defect.

Getting started also asks whether the page says the project is maintained, experimental or finished. After what a repo is, that's what a visitor asks next, and the answer decides whether they run it, build on it or only read it. It's a flag, like contributions: saying the status is one line, and which status is true is the user's call, so the fix proposes one for them to confirm. Quick mode leaves it out. It reads a README's opening, headings and install section, which can miss a status said elsewhere, so a provisional flag there would be wrong too often.

It sits in Getting started, the question about what a visitor can do with the repo, rather than in an eighth question, which would change the counts script, the template, quick mode and every eval case. Before 0.8 no question asked it: Facts checked that a stated status matched its source, and the checklist before archiving that an archived repo says it stopped. Tone for users, one of 0.8's audiences, asked the same thing until this moved it, so it's now checked once, for every audience.

Commit dates and version numbers don't count as saying it: a visitor reading them is inferring, which is what the question asks the page to spare them. A table of the project's stages, each with its status, does count when it shows where the whole project stands, such as earlier stages done and the current one under way. Opus 5.5 and Sonnet 5.5 split on such a table (Which model a review needs, below), and this rule settles it.

A description the review suggests is kept to GitHub's limit of 350 characters (`docs/github-facts.md`). The first review to suggest copying a manifest's description to the repo gave a command GitHub refused, since the manifest's ran to 462 characters, and a manifest's description has no reason to stay that short. The skill has Claude count the characters with code, as it recounts the numbers in its own prose, since a count by eye is unreliable at this length.

### Questions for each audience

The questions were written for one reader: someone deciding whether to hire or work with the user, since the plugin began as a portfolio review. Tone asked whether a repo would "land with a potential employer or collaborator", which misjudges a maintained library, whose readers are deciding whether to depend on it, and a research repo, read by others in its field. `for:users` and `for:researchers` judge those repos for their own readers, and employers stays the default, as the plugin's first purpose.

The audience changes Tone, Jargon and Evidence, the three questions whose answer depends on who is reading:
- Tone asks what each audience needs to hear: employers the author's judgement and what they learned; users what it's for, what it supports and where to get help; researchers the question, method, earlier work, limits and how to cite it.
- Jargon moves its line with the reader's knowledge. An engineer from outside the field needs the field's terms defined; a practitioner or a researcher knows them, so only the repo's own terms, and terms used in an unusual sense, need defining. Pressing the field's terms on a practitioner would ask the README to explain what its readers already know.
- Evidence is pressed hardest on what each reader acts on: for users the claims they'd rely on (speed, compatibility, stability), with the versions they hold for; for researchers reproduction of every result and the comparison behind any claim to beat earlier work.

Hook, Findable, Facts and Getting started read the same for everyone: a visitor of any kind needs to see what the repo is, find it, trust its facts and start using it. The recommendation doesn't change either, since what to do with a repo depends on the repo, not on who reads its page.

The audience comes only from the argument, never from the README. The backlog item proposed taking it from the README when the README names its readers, but that is a judgement a run would make differently from the next, and 0.8 is about calls that hold steady between runs: a library's README that says "install it with pip" could be read as naming users, or not. The argument gives the same audience every run, and the scorecard shows which one a review used. A re-run's since line names a change of audience first, because Tone, Jargon and Evidence can move for that reason alone, and a run from before 0.8 has no `audience`, so it counts as employers, which it was.

Quick mode and triage ignore `for:`: quick answers Hook, Findable and Getting started, which the audience doesn't change, and triage runs no questions.

### The recommendation

There are five actions, one per repo: keep, publish, archive, make-private and delete. The tie-breaker is "prefer the action that loses least": archive over make-private when anyone else has starred, forked or opened an issue, and make-private over delete whenever anything of the user's is in the repo.

A private repo can be kept or made private, and the two used to blur: on 2026-11-21 a make-private review of a private repo read the action as "leave it private", and on 2026-11-22 a quick review, finding no action for a private repo not worth showing, gave keep and asked whether it stays private. So make-private on a private repo means leaving it private for good, and keep means it stays private only until it's ready to publish, which is the difference the user acts on.

For make-private and delete the page isn't worth fixing, so the verdict's fix is the action, or the first thing to do before it, and comes from no question. The verdict used to need a question's number all the same, and the page showed "Most important fix · question N": reviews filled it each by its own reasoning, a make-private review with 6 and a delete review with 1. Now `question` is empty for those, and when everything passes, and the page shows no number.

The checklist before archiving comes from the work done on a real project before it was archived. A finished project archived with a proper account of what it was, why it stopped and what the author would do differently is a stronger portfolio piece than an unexplained abandoned repo.

### A scanner for secrets before publishing

Reading `git log` for secrets is weak over a long history, so the check before publishing runs a scanner. Of the scanners compared on 2026-11-20, betterleaks and gitleaks both scan the full history locally under MIT; betterleaks is maintained by gitleaks's original author and was the user's pick. trufflehog is AGPL-3.0, and GitGuardian's ggshield sends the code to its service. Calling a tool installed on the user's machine isn't bundling it, but a copyleft tool still wasn't wanted.

- **The full history, once the user agrees.** Step 1's clone of a GitHub repo is shallow, and a scan of a shallow clone finds nothing in the commits it lacks: a key committed and later removed, or one on another branch. So the scan fetches the full history and every branch first. That fetch can be large for a repo with a long history, and the scan matters only before publishing, so the review asks before it rather than clone every private repo in full, as Step 1 once did. With no answer, as in a scheduled task, the item stays `todo` and says the scan didn't run.
- **Detection only.** Both major versions can send each secret found to its provider to test it. That would send the user's secrets to third parties from a review that only recommends, so the script never asks for it, and with v2 turns it off explicitly, since an environment variable can turn it on.
- **Both versions.** Homebrew installs v1 while v2 is a release candidate with other flags and another report format. The script picks by `betterleaks version` and one `jq` reads both reports, so a user on either gets the scan.
- **Redacted, and never copied.** The report holds no secret values, and the review never copies one into the scorecard, the fix prompt or the reply, which are published or pasted elsewhere.
- **Findings stay out of the fix prompt.** Removing a secret from the history means rewriting it, which a commit can't do, and the key has to be revoked at its provider first. Both are the user's.
- **No install on the user's computer.** The review doesn't install software there. Without betterleaks it searches the history as before, marks the item `todo` and says the scan didn't run, so a missing scan never passes silently.
- **A fetch on claude.ai.** There the clone is in the session's own VM, which has no betterleaks but may download it, and which nothing else uses. So the review fetches the release it was checked with (1.10.1, the stable one) into a folder of its own there, and runs it only if it matches the release's `checksums.txt`. The checksums come from the same release, so they catch a broken or swapped download, not a release tampered with at its source; the release's sigstore bundle isn't checked. The fetch refuses to run outside Linux, so it can't land on the user's Mac. Raise the pinned version only after checking the new release's flags and report.

### GitHub's secret scanning for public repos

GitHub scans a public repo for secrets for free, but only once the owner turns it on, and few do. So a public repo the review recommends keeping or archiving gets an item saying whether it's on, with push protection, and listing any alert open. It doesn't replace betterleaks before publishing: GitHub offers it on a user's private repos only on an enterprise plan, and on a public repo it runs only once the code is out. The GitHub MCP's `run_secret_scanning` was ruled out for the same reason as a hosted scanner: it sends what it scans to GitHub, and scans snippets rather than history.

- **For keep, only when there's work.** A kept repo has no list before an action, and an item that says scanning is on would be noise on every scorecard. So keep gets a list, "While keeping it", only when scanning is off or an alert is open. Archive lists it always, as it does every item.
- **Read, never changed.** The review could turn scanning on through `security_and_analysis`, but it only recommends: turning it on and closing an alert are the user's, and stay out of the fix prompt.
- **Unread is `check`, not `todo`.** GitHub shows the settings only to the repo's admins. A review that can't read them doesn't know they're off, so it says to check, as it does for a pin it can't read.
- **No secret's value.** The command prints each alert's number, kind, date and link, and nothing else, so a value can't reach a page that's published or pasted elsewhere.

### Feature is separate from the action

Featuring (pinning on the profile) is a yes or no alongside the action, not a sixth action, because the two combine: an archived project can still be one of the best pieces on a profile. Pinning is a step towards featuring, not a decision of its own. A profile shows at most six pins, so featuring is a choice made across all of the user's repos, which is why portfolio mode ranks the pins.

### Reading the pins

GraphQL is named once, in Step 1's pins, with where it works and where it's refused. Before, the settings bullet said it wasn't available at all, which was true only on claude.ai, and the next bullet used it. On claude.ai it goes through `device_bash` only when a folder is already connected: a review on 0.7.0-dev.2 sent the query there with none, and `device_bash` refused it unrun. Asking the user to connect a folder would put an approval in front of a review for the pins alone, which the profile page gives well enough.

The profile page's pins are a summary, and it can leave some out: on claude.ai on 0.8.0-dev.1 it named 4 of 6, and a review called a pinned repo "not pinned now". So a repo missing from a summary that names fewer than six has an unknown pin (`pinned: "unknown"`), and the feature call asks the user to check rather than recommend pinning what may already be pinned. Six names is the most a profile holds, so a summary naming six is complete. A profile with fewer than six pins gets "pin unknown" for every other repo, which costs a check the user can make at a glance. Triage counts an unknown pin as not pinned: an unchanged fork nobody uses stays a clear delete, since deleting it loses nothing of the user's even if it was pinned, and its row shows the pin as unknown. When the pins couldn't be read at all, the review goes without them rather than take an earlier scorecard's: pins change, and an old list would read as current. The Pinned item before featuring is then `check`, not `todo`, since nobody knows whether pinning is left to do.

### Other people in the review

Who else built a repo, and whether the people who came to it got an answer, say as much about it as its stars, so the Outcomes panel lists them: Contributors and Waiting on you. Like the rest of the panel they get no pass or fail; they feed Tone, Getting started and the fix prompt instead.

Contributors come from the commits API rather than `git shortlog` on the clone: a public repo is cloned with `--depth 1`, which holds one commit, and the API gives each commit's login where GitHub links one, so a person is named by login and otherwise by the name on their commits, never by email address. A commit with no login counts as the user's when its name appears on any commit carrying the user's login: on the account it was built on, one repo had 8 of its 17 commits under the user's name with no linked login, and a rule that counted only logins would have listed the user as a contributor to their own repo. A script groups them, as the reply counts are, so the numbers on the page aren't counted by hand. The House style's check on whose work it is, before writing a history in the first person, reads the same list: it used to say `git shortlog -sn`, which on the `--depth 1` clone counted one commit, as two reviews in the live check of 2026-11-22 found.

Co-authors count too. GitHub's own Contributors sidebar counts the people named in `Co-authored-by` trailers, but the commits API's author and the contributors endpoint don't (`docs/github-facts.md`), so a repo built in pairs, or from squash-merged pull requests whose other authors GitHub lists in trailers, would look like solo work to Tone. The listing reads the trailers from the commit messages it already fetches, so it costs no extra call. It leaves out coding assistants and bots by their trailer's email: an assistant signs nearly every commit it helps with, so it would sit at the top of every repo's list, and Tone's credit is for people. Co-authored commits are counted apart from authored ones, so the page shows who wrote the commits and who shared in them.

Tone is flagged, not failed, for shared work presented as the user's alone, because how much credit a contribution needs is a judgement the user makes; the fix names the others so the change is easy. The rule names both halves of the test, a claim of the user's own making and a share of that thing in someone else's commits, and says flagged however plain the claim, and never pass however well the rest reads. A shorter wording let the `other-people` case miss the flag in one of three runs on each of Opus 5.5 and Sonnet 5.5, between two pulls: the definition of fail fits a claim that's plainly untrue, and Tone's question, mostly about voice, passes a README whose voice is right. Whether a repo takes contributions is a flag on Getting started for the same reason, and it's met by saying either way: a repo that doesn't want them is fine once it says so.

The fix prompt drafts a reply to each issue or pull request waiting on the user, under its own status (`reply`), so the page's filter can show the replies apart from the edits. The review never posts one, and the prompt tells Claude Code not to either: a reply speaks for the user, so it's theirs to post, edit or drop.

### Similar repos

They show what a repo adds, which topics it lacks, and where to point readers of an archived repo. They are described only from what their own pages say, never as copying or influencing one another, the same rule as the `stargazers` skill. GitHub search can't find tools hosted elsewhere, so projects the README names are added by hand.

A similar repo is read from its search item and a README-only clone, never its own API path. The search item holds every field the panel records (`docs/github-facts.md`), and on claude.ai a repo that isn't attached is refused under `repos/`: two reviews on 0.6.0's dev builds called `repos/OWNER/REPO` for a similar repo anyway and were refused, so the step says the search holds every field and names the path not to call.

The user doesn't maintain the similar repos, so they aren't judged: a pass or fail on someone else's page is a verdict the user can't act on. Each is described instead by how it bears on the user's repo, in six answers, each feeding one call about it: Overlap (whether it belongs on the list), Difference (the Hook, and the feature call), Alive and Mention (which tools an archived repo's status section points to or names), Found by (Findable's topics) and Worth borrowing (a fix, only for a failing or flagged question). The answers are words from fixed lists, not grades, so they can't be read as a score. They come from the search result and the README opening the panel already reads, so they cost no request and work on claude.ai.

The first live check, on 2026-11-22, set most of their rules. Difference says only what the user's repo adds, since three of five Differences for one repo remarked on the other repo's README instead. Mention follows from how the two repos relate, in a fixed order, not from the recommended action: a keep review gave every repo `no`, because a keep repo has no status section to name them in. Found by counts only words absent from the repo's own description, topics and README opening, and the topic search is skipped for a repo with no specific topics, where the check made topics up. "Maintained" means pushed in the last year and not archived: a line a run draws the same way each time, and long enough not to drop a finished tool that is still looked after.

### The scorecard page

The page is one template, `skills/repo-review/scorecard-template.html`, filled with the run's JSON. It renders all five modes: a single review, the portfolio page, triage, the quick review and the profile review, which is a single review's layout with three questions, the pins and the drafts. It's a separate file so it isn't retyped on every run. A re-run republishes to the same artifact, so the page keeps one URL and can show what changed since the last check. Scorecards published before the skill was renamed have the title "Portfolio repo check: …", and re-runs still find them.

A single review's page puts the decisions first and the evidence behind them later: the recommendation, the most important fix, the questions' strip and then the fix prompt, which is what most visits come for. The sections a visit reads only to check a call start closed, each with a summary that says what's inside: the changes since the last check, the recommendation's signals, its before-lists (with how many items are to do), the Outcomes panel and Similar repos. Before, the fix prompt came after Outcomes and Similar repos, more than a screen below the fix it carries out. The question rows stay open, since they hold the quotes the page stands on, and the strip links to each one.

### Where the fix prompt's edits land

The fix prompt follows the repo's own rules on branches first, and the user's instructions over both. Without either, a public repo, or one others commit to, gets a branch and a pull request, because its main branch is what visitors and contributors see. A private repo only the user commits to gets commits on the current branch, left unpushed: a pull request there is a review step for an audience of one, and the unpushed commits give the user the same chance to review.

### Reply counts come from the page's data

The reply's pass, fail and flagged counts are printed by a script from the page's JSON, not counted by Claude. Counted by hand they drifted: one review's reply said 2 pass, 0 fail, 5 flagged where its scorecard had 0, 5 and 2. The script reads the same data the scorecard renders, so the two can't disagree, and it refuses to count when there aren't seven questions or a status is unknown, since a wrong count is worse than none.

A re-run's reply starts with what changed since the previous run, since a user re-running after fixing things wants that first, and Step 3's list reached only the page. The same script prints it from this run's JSON and the previous run's, saved from its page in Step 1, so it can't drift from the two pages either: each status that moved and a change of action, or that none did. It names each move with this run's label and matches the questions by order, since a page from before 0.7 calls questions 4 to 6 by their old labels. A previous page it can't read gets a line that says so, rather than a guess. Fixes that landed aren't counted: Step 3 lists them as prose, and a status that moved to pass already shows the ones that mattered.

## repo-review: the modes

### Steps for one mode live in their own file

`SKILL.md` loads in full on every run, so a single review used to carry the portfolio and triage steps it never runs. Those steps are in `portfolio.md`, `triage.md`, `quick.md` and `profile.md` beside it, read only in their mode, so a single review loads the shared rules and Steps 1 to 6, and changes to triage don't grow every review. A portfolio run reads its file before starting, since it holds how a portfolio run logs its time, not only Step 7. Each mode file names the sections of `SKILL.md` it relies on.

The quote checker is a file, `verify_run.py`, copied into the working folder the way the template is, so it's run as written rather than retyped from the page. The supporting files load on claude.ai by the same route as the template, which was seen to work there (`docs/github-facts.md`); a script copied that way has been seen to run in both places, and a single review in Claude Code left the mode files unopened.

### Arguments are keywords, not placeholders

Several repo URLs with no mode word name no mode. On 2026-11-21 ten URLs given that way ran as ten separate one-draft reviews in subagents, side by side, which `portfolio` exists to avoid. A quick review and a portfolio review are both fair readings, at very different costs (13.5 s a repo against two or three minutes), so the skill asks, offering quick first since it's the cheaper look and names the repos worth the full one. Without anyone to ask it runs quick, the reading that costs least if it's wrong.

A bare `repo-review` is the same case with less to go on, so it asks too, offering the three ways in a user without a URL to hand most likely wants. The repo in the current folder comes first when there is one: in Claude Code the session usually starts in the repo the user is working on, and that review is the pre-push check. Then quick and triage, which need no list of repos. With no one to ask it runs quick, for the same reason as above. A portfolio run isn't offered: with no repos named it reviews every one in full, which is the run to choose deliberately, after a quick review or triage has named the repos worth it.

A portfolio run of more than 10 repos says what it will take before it starts and offers quick instead, since it's the costliest mode and nothing before it showed the cost. The figure is about five minutes a repo, from full reviews of 324 s and 331 s in Claude Code on 2026-11-22, rounded down since a repo with less to read takes less, and on claude.ai one approval a repo, since a review attaches its repo first. The threshold is above 10 because quick's and triage's `next` commands hand on 10 at most, so following one never stops to ask. Triage's cost is mostly the attaching on claude.ai, which it already counts in approvals; it now gives the time too, at about 10 s an approval, from an `Attach` step of 108 s for 11 on 0.3.0.

Each skill reads its arguments as words (`portfolio`, `triage forks`, `org:NAME`, `since:2026-01-01`, `no-publish`) rather than through Claude Code's positional placeholders (`$0`, `$name`). The modes take lists of any length, and a draft can be pasted text with spaces, so a fixed position for each argument would misread most calls. The `argument-hint` in each skill's frontmatter shows the words in Claude Code's autocomplete.

The names say what a mode costs and what it's for. Portfolio mode was called `overview`, which sounds lighter than `quick` though it's the costliest mode, a full review of every repo then a ranking; it's named after the page it publishes, and `overview` still runs it, so commands saved from older pages keep working. `contributions` took the user's organisations as `own:ORG`, while `own` in `triage own` means repos that aren't forks, so it takes `orgs:ORG`, with `own:` still read. Every skill that takes a repo takes its URL or `OWNER/REPO`, the form `gh` and GitHub's search use. In `repo-review`, `OWNER/REPO` could also be a relative path, so an existing folder or file of that name is read as one.

Claude Code still fills those placeholders wherever they appear in `SKILL.md`, code blocks included (`docs/github-facts.md`), so no `SKILL.md` holds a `$` before a digit or `ARGUMENTS`, and none declares `arguments` in its frontmatter, which would make names such as `$email` placeholders too. Claude Code's docs give `\$0` as an escape, but a claude.ai run may not strip the backslash, so the commands avoid the form instead: `sed` in place of awk where a field number was needed, and a named awk variable (`$email`) where awk stays. A test fails on any that come back.

`no-publish` exists for working on the skill: a test run of a changed rule or template would otherwise republish the live scorecard.

### Quick mode

Full reviews take two or three minutes a repo, and a portfolio run over many repos takes as long again for each, while triage only sorts. Quick mode is the at-a-glance review between them: it answers Hook, Findable and Getting started for each repo from GitHub's repository search and the README alone, on one page with a row per repo. Those three are the questions a search result and a README can settle: the search item carries `description`, `topics` and `license` (`docs/github-facts.md`), and the README comes from the clone that checks out nothing else. The other four need the files behind the page (Facts, Evidence), a reading of the field (Jargon) or the page's whole voice and its contributors (Tone). Getting started leaves out whether the repo wants contributions, which needs its settings and issues.

- **One search, no attaching.** The listing comes from repository search, with `archived:false` and without `fork:true`, which gives every field needed for all the user's own repos in one call, private ones included, and answers on claude.ai with nothing attached. Only a private repo's README needs attaching there, as in triage. Forks are left out: their README is mostly their parent's, and triage sorts them.
- **Provisional, and its own page.** Its statuses and actions are provisional, as triage's are, and it makes no feature call, which needs Evidence and Tone. It publishes to a "Quick review" page and never to a repo's scorecard, so a quick run can't replace a full review's page. Its `next` command hands the repos with a fail or flag to `portfolio`.
- **Quotes are still checked.** Each status carries a quote, and the quote checker runs against each repo's README clone, since an at-a-glance page that misquotes is worse than none. The checker skips quotes from a repo's description, and in the first live check two of those, typed rather than copied, were wrong, so the search listing is saved to a file and a second check matches each description quote against it.
- **Fail or flag, as the full review.** In the first live check the one disagreement with a full review was Getting started for a repo with a licence and no word on how to use it: the quick run flagged it and the full review failed it. Getting started asks whether the page tells a visitor how, so a README that doesn't fails it, in both. A description without topics, or the reverse, is flagged: part of Findable is met.
- **Left out.** The profile README repo (`OWNER/OWNER`) is the profile's page, not a project, so Findable and Getting started don't apply to it. The `next` command leaves out repos whose likely action is make-private or delete, since a full review of a repo not worth showing is time spent on nothing the user will publish.
- **What it costs.** In the first live check, on 2026-11-22 in Claude Code, a quick review of 17 repos took 229 s, 13.5 s a repo, where full reviews of two of them took 324 s and 331 s. It agreed with those two on five of six statuses and on both actions. The reply's counts come from the counts script, which checks that every repo has the three questions in order.

### Triage settles only what loses nothing

Triage reads the API alone, so it can't judge a page. It calls a repo `clear` only when deleting it loses nothing of the user's and nothing anyone else uses: an empty repo, or an unchanged fork nobody else has starred, forked or opened an issue on, and that isn't pinned. Everything else gets a provisional action and goes to the full review.

A fork with commits beyond its parent is never clear. A real run showed why: a fork looked like it held nothing of the user's, because GitHub's author filter found none of their commits, yet it held six commits they had made under an email not linked to their account.

Stars count only when someone else gave them. `stargazers_count` includes the owner's own star, and on 2026-11-21 triage gave one repo "A finished prototype with a star" as its reason to archive, when the star was the user's own, given the day the repo was created. Triage reads which of the account's repos the user starred from one listing of their stars, `user/starred`, rather than one stargazers call per starred repo: it costs one call per 100 repos the user has starred, a single call for an account with 57, against one call per starred repo, and `stargazers` already leaves the user's star out the same way. A star matters to the calls only when it's the only one: two or more always include someone else's. So where the listing is refused, as `user/` paths are on claude.ai, triage reads the stargazers of an attached repo with one star, and for an unattached one says the star is possibly the user's: it still keeps the repo from a clear delete, the direction that loses nothing, but isn't a reason on its own.

A triage writes each repo's reasons and questions anew, even when nothing about the repo has changed, and takes only the forks' parents from the previous page. The second triage on claude.ai reused reasons word for word, which nothing asked for. A reason records the rules it was written under, so a carried-over one keeps the old call after a rule changes, with no sign on the page: after the own-star change, a repo whose only star was the user's would have gone on saying "a finished prototype with a star". Parents are different: they're a fact about GitHub, not a call, and reading them again would mean attaching every fork on claude.ai. The comparison with the previous page names each repo whose action changed, so the same call in other words adds no noise there.

Triage reads forks and the listing by routes that work on claude.ai too:

- **A fork's commits beyond its parent** come from a clone of the fork without trees or files, with every branch and tag of the parent fetched into it, then `git rev-list --count` and `git log` on every branch of the fork against them. The compare API is refused across forks on claude.ai, and lists at most 250 commits anyway. The clone costs the parent's commit history: 24 MB and a few seconds for erlang/otp, through claude.ai's proxy as in Claude Code, and about the same with its 30 branches and 576 tags as with its default branch alone. A clone left from an earlier run is fetched again rather than reused, since a stale count could mark a fork clear.
- **Every branch counts**, not the default branch alone. The first triages counted from `HEAD`, and 12 forks marked clear on that count turned out to hold the user's commits on other branches (`develop`, `grails-2.5`, a GitHub web edit's `patch-1`), which they found only after deleting them. The parent's tags count as well as its branches, so a fork's copy of an upstream release branch that the parent has since deleted holds nothing beyond it once the release was tagged. Nothing is read from the parent's default branch, so nothing about the parent needs the API, and no branch name goes through the shell, where zsh had read part of one as a modifier.
- **Whose commits they are** is judged by the author's name, because git carries no logins. The old rule counted a commit with no login as possibly the user's, because GitHub's author filter missed commits made under an email not linked to their account (above); judging by name keeps that, and the email's domain, never the address, still lets the user recognise a former employer's.
- **The user's addresses** count too, so a commit made on a work machine under another name, such as "Workstation User", is theirs without asking. The user names them, with `emails:` or in their instructions or memory, as `contributions` takes employers: they're facts about the user, so they stay out of the plugin. Step 1's command compares each commit's address with them in the shell and prints only `yours` or `-` beside the domain, so no address reaches the model's output, the page or the reply; the footer gives only how many were used and where from. Addresses, not domains: a domain takes in everyone who committed under it, so an employer's domain would count a colleague's commit in the same fork as the user's, and a public mail provider's would count strangers'. The footer suggests `emails:` when a fork has commits that may be the user's, since that's when it would help.
- **A fork's parent** is given only by `repos/OWNER/FORK`, which on claude.ai needs the fork attached. A parent doesn't change, so the triage page records each fork's, and the next triage reads it from there and attaches only the forks new since. Its branches can change, so they're fetched each time rather than recorded.
- **Attaching** happens in whatever mode the chat is in, and asks for Manual mode only for a repo Auto mode refuses. Manual mode asks before each call, so N repos took N approvals, and Auto's refusals of `add_repo` on 2026-11-20 didn't recur: 74 attaches in one chat on 2026-11-21 and 5 of 5 on 2026-11-23 went through with no prompt. So triage asks once, up front, for every repo it needs attached. A first triage, with no page to read parents from, needs every fork and private repo (72 on the account it was built on), so past 10 approvals it says Auto mode attaches them without asking, or that the first triage can run from Claude Code, which attaches nothing; later triages read the parents from its page. A repo that isn't attached goes to review: triage settles only what it can see loses nothing.
- **The listing's fields** on claude.ai come from one repository search, since `list_repos` gives no stars, size or licence. Search leaves forks out unless asked, hence `fork:true`.
- **Pull requests to the parents** come from one search over all the user's pull requests to other people's repos, rather than one per fork. The search API allows 30 requests a minute, which an account with more than 30 forks with commits would pass; one search of 100 a page stays well under it, up to search's own cap of 1000 results. `-user:OWNER` leaves out only the user's own account, and a fork's parent is never in it.
- **An organisation's triage** stays in Claude Code: on claude.ai `orgs/NAME/repos` is refused, and nothing there gives the user's admin rights, which decide what triage may call clear.

An organisation's triage is stricter than the user's own. Other people may rely on an organisation's repos, and only its admins can archive or delete them, so an unchanged fork there goes to review instead of being a clear delete, and a repo the user isn't an admin of is marked as an admin's call. Its page has its own title, so it doesn't replace the triage of the user's own repos.

### One review command per row on quick and triage pages

The quick and triage pages end with one `next` command for up to 10 repos, which is the user's whole next step only if they want every one reviewed in full. Each row with a fail or flag, or marked `review`, also carries its own `/github-curator:repo-review URL` with a copy button, so the user can pick. The page builds it from the row's `link`, falling back to `OWNER/REPO` when the link isn't a GitHub URL, so the run's JSON needs no new field and pages already published get the button on their next run. A row that passes, or a clear delete, has nothing for a full review to settle, so it has none.

### One fix prompt per repo on the portfolio page

The portfolio page carries each repo's fix prompt as its scorecard has it, with a copy button on that repo's row, so acting on it doesn't mean opening every scorecard. Each prompt stays separate, and copies the same text as the scorecard's "All": a fix prompt's edits, branch and checks belong to one repo, and Claude Code runs it in a session in that repo, so one prompt for several repos would have nowhere to run. The page builds the text with the scorecard's own function, so the two can't drift apart.

### Profile mode

The profile is the first thing a visitor sees, and the scorecards judge repos one at a time, so nothing checked the bio, the pins and the profile README together. `repo-review profile` does, in its own mode file, `profile.md`.

- **A mode, not a skill.** It reads the pins as Step 1 does, writes its page from the scorecard template, checks its quotes with `verify_run.py` and follows House style and Timing. As a mode it reads those from its own folder. As a separate skill it would read another skill's files, which works in Claude Code but is untested on claude.ai, or carry copies that drift.
- **The pins come from reviews already run.** Ranking pins needs a feature call per repo, which takes a full review: about five minutes a repo, and an hour for a dozen. The mode reads the newest portfolio page's ranking and the feature calls on the user's scorecards, and lets a scorecard newer than the portfolio page settle its repo. When there are none, it recommends no pins and gives the `portfolio` command for the repos it would need, rather than ranking from a lighter look that the scorecards might then contradict.
- **Three questions.** Introduction, Pins and Facts are the ones a profile can fail on its own. Introduction asks what a visitor learns about the user's work from the name, the bio and the README's opening. Pins asks whether the pins match the feature calls. Facts asks whether what the README states is still true: a pinned or linked repo since made private shows a visitor a 404. The repo questions about evidence, jargon and getting started belong to the repos the profile points to.
- **Plain copy.** The draft README and bio say what each thing is: who the user is, what they work on, and one line per pinned repo from that repo's own description. They leave out lists of languages, figures such as stars or followers, stats cards and slogans. Those are common on profiles but tell a visitor less than the repos do, and a figure goes stale.
- **Drafts rather than a fix prompt.** The profile README is one file and the bio is a setting, so the page gives both with a copy button. A fix prompt's branch and pull request would add steps to a one-file change, and pins and the bio can't be changed from Claude Code without changing the account, which the review never does.
- **The user's own profile.** The bio comes from `user`, which answers on claude.ai where `users/LOGIN` is refused (`docs/github-facts.md`). Another person's profile would need `users/LOGIN`, and judging it is no use to them.

The links in the profile README are checked with one repository search, `repo:` per link: search answers for the rest when a `repo:` names a repo or owner that doesn't exist, so the repos it leaves out are the ones a visitor can't open. It runs on claude.ai with nothing attached, where reading each repo would need it attached first.

The first runs on a real profile, on 2026-11-24 in Claude Code and on claude.ai, settled five rules:
- **Employers from the profile.** With no `employers:` given, an owner the bio or `company` names counts as an employer. Whether to show an employer's work is the user's call, and getting it wrong in that direction only keeps work off the draft, while the other way puts it on the profile. `company` alone wasn't enough: on that profile it was empty and the bio named the employer.
- **What the user declined stays out.** A re-run's draft put back a list of contributions the user had removed after an earlier draft suggested it. So the page carries `draft.declined` from run to run, and adds to it whatever the previous draft had that the README now lacks. A comparison with the previous draft alone would forget a removal after one more run.
- **`check` for a pin the summary may have missed.** On claude.ai the pins come from a page summary that can leave some out, so a recommended repo it doesn't name may be pinned already. Telling the user to pin it would be wrong as often as right.
- **One pin to a quote.** A list of pins joined into one line isn't a line from anywhere, so it can't be checked as a quote.
- **The bio, not the status message.** The profile page shows both, and by one chat's account its summary gave the status as the bio. `user` gives the bio on claude.ai, so the summary is only a fallback.

## The other skills

### Most-starred repos in `stargazers`

A stargazer's three most-starred repos say most about their field, but GitHub can't list someone's repos sorted by stars (`docs/github-facts.md`), so the skill reads every page and sorts them itself. That costs one call per 100 repos: one for most people, but tens for an organisation with thousands. Repository search can sort by stars in one call, and works on claude.ai, but its limit is 30 requests a minute, which a run of 30 profiles, each with an organisation, would pass.

### Stargazers' profiles on claude.ai

Stargazers' profiles come from the profile page by WebFetch when `users/LOGIN` is refused. It's a summary, labelled as one, with no latest activity or most-starred repos, so the pinned repos' descriptions stand in for the field. On claude.ai each fetch waits for the user's approval unless its link is already in the conversation, and a prompt nobody answers stops the fetch. So the skill warns before the first one, and says that Always allow for the site, where a prompt offers it, lets the rest through; `repo-review` gives the same notice before it fetches the user's profile for the pins. GitHub rate-limited three of the first six pages fetched one after another, so the skill waits 10 seconds before each fetch, tries a refused page once more after 30 seconds, skips one refused twice, and stops after three skipped in a row. The 10 and 30 seconds are a guess from one run (**unverified** beyond it). When no profile could be read, the review's list says "Not available" with the reason, since "None in the same field" would report a judgement never made. A repo no one else has starred gets one fixed line, "None: no stargazers besides you", since reviews left to word it wrote three different ones.

### Forks are read with git, from one clone of the repo

`forks` clones the user's repo once, treeless, and fetches each fork's branches into it under `refs/forks/OWNER/`, then lists the commits on them that no branch or tag of the repo holds. One clone serves every fork, and each fetch brings only what that fork adds. It reads every branch, as triage now does for the user's own forks, since a fork's work is often on a branch of its own (the first real run found one fork's only commits on `grails3`). Git also works where the compare API doesn't: on claude.ai it's refused across forks, and the forks themselves can't be attached.

When the user's repo is itself a fork, its parent's branches and tags are fetched into the clone as well: a fork of it that has since pulled in the parent's later commits would otherwise show them as its own.

Only forks pushed to after they were made are read. GitHub's listing gives `created_at` and `pushed_at`, and a fork nobody pushed to holds nothing of its own: in a sample of 20 forks of a repo with 5,606, every fork with commits of its own was pushed to after it was made. The one fork not pushed to that showed a commit beyond the repo held the upstream maintainer's, on a branch the repo has since deleted. That cuts the work to about one fork in seven there, and the 30 most recently pushed are read unless `all` is given, as `stargazers` reads the 30 most recent profiles.

Commits are listed by the author's name and never an email address, since these are other people's, and up to 20 per fork: a fork with thousands most likely carries history from somewhere else, and listing it says nothing.

### Three groups in `contributions`

A merged pull request to someone else's project is evidence someone else's maintainers reviewed and accepted, but not every pull request to a repo the user doesn't own is that. Issue search's `-user:LOGIN` leaves out only the user's own account, so pull requests to the user's own organisations come back too; on the account it was built on they were more than half. Those are counted, not listed. The user's own organisations are the ones they're an admin of, since a membership alone could be an employer's.

An employer's repos can't be told apart from the API: on that account the employer's 72 pull requests went to public repos, so visibility doesn't separate them. So the user names their employers, with `employers:` or in their own instructions or memory, which keeps the names out of the plugin and works on claude.ai, where there's no local file to read. Without them, the reply names the owners with the most merged pull requests and asks. Pull requests to private repos are searched apart (`is:private`) and counted without their names, because a visitor can't see them.

The groups are counted by a script from the search's own results, and its total is checked against the search's `total_count`, for the same reason the review's reply counts come from the page's data: counts made by hand drift. Stars come from one repository search with up to 40 `repo:` qualifiers rather than one call per repo, because `repos/OWNER/REPO` is refused on claude.ai for any repo not attached to the session, while search answers there.

### Traffic keeps one document per snapshot

GitHub serves 14 days of traffic, so a history has to be saved before each day drops out. `traffic` saves what GitHub holds into the database of a page, as one document per snapshot, and the page merges them, a later snapshot winning for a day both hold, since the last day of a snapshot is partial. A run then only ever creates a document. Keeping one document per repo instead would mean reading it back and merging on every run: the database refuses a write to an existing document without the version last read, and its export saves a document's body without that version, so the merge would carry the run's whole history through the conversation. A snapshot of 74 repos is about 19 KB, because each repo keeps the first and last day GitHub gave and only the days with traffic: the database takes 256 KiB per document and 25,000 documents, so a weekly snapshot fits for an account with several hundred repos and for centuries.

The page holds no data of its own, so a run needn't republish it. It carries a version in a `<meta>` tag, and a run republishes it only when the skill's copy is newer, so a fix to the page reaches it on the next run.

The charts start at the latest first day in the first snapshot. GitHub's 14 days end earlier for a repo with no recent traffic, so before that day only some repos are held, and a total across them would fall for want of data rather than visitors. Unique visitors and cloners are kept but not shown: GitHub's daily uniques can't be added across days.

It covers the user's public repos, forks included, as the hand snapshots before it did, because traffic for private repos needs a paid plan. On claude.ai a repo's traffic needs it attached with push access, and a scheduled run can't attach, so `schedule` attaches them in the chat that creates the task.

An organisation's repos come in only when it's named with `orgs:`, the word `contributions` and `profile` take. Taking every organisation the user is an admin of would need `user/memberships/orgs`, which claude.ai refuses, and would chart organisations the user may not want on the page. A named list also travels in a scheduled task's prompt, and on claude.ai one search with a `user:` qualifier per owner lists them all. The page shows each repo by its name while it holds one owner, and as `owner/name` once it holds several, since two owners can have repos of the same name.

## Measuring

### Timing

Every page carries the time and the GitHub requests each step took, so a change made to speed a mode up can be measured. The times are wall-clock from the end of one step to the end of the next, so they include Claude's own work between tool calls. That's what the user waits for, but it can't be told apart from time spent waiting on GitHub, and a skill can't read its own token use.

The request count comes from the rate limit's `core.used`, read at each step's end, rather than from Claude counting its own calls: reading the rate limit costs no request, and it counts every page of a paginated call, which a count of commands would miss. Search requests have their own count, which resets every minute, so they're counted by hand; GraphQL has its own limit and isn't counted. Traffic requests don't raise `core.used` at all (`docs/github-facts.md`), and a review always makes the same four, so the skill names the gap rather than counting them. Every timing line runs in one shell, so the log has one file and one clock. A step that spans GitHub's hourly reset has no count. Reads of the rate limit can also disagree within one window (`docs/github-facts.md`), so the conversion takes resets up to a minute apart as one window, since a real reset moves it on by an hour or more, and gives no count across a read whose `used` falls. A stray read then costs the rows either side of it, and a review's total still holds. Anything else using the same account at the same time inflates the count, as a claude.ai session and the user's own `gh` were seen to. The logging line keeps `gh`'s output only when the call succeeds, because on an HTTP error `gh` prints the error body to stdout, and the conversion skips any line it can't read.

Each step's line is the last thing in its command. A line is stamped when its command runs, and Claude writes a whole command before it runs, so anything written into the same command as the line is timed to the step the line closes. In the cold overview of 2026-11-20, one command wrote the `Compare` line and then the whole page's JSON, so `Compare` took 35 s and the two steps after it 1 s each. Work that comes before the line is timed right when it's the closing step's own, so the rule forbids only what comes after it.

Timing lists the work each step holds, not only the step's name, and the rule on the logging command names the joins (`&&`, `;`, a newline) that bundle work with it. Where only a step's name marked the boundary, runs put work on the wrong side of a line: on 2026-11-21, three of eight reviews run as subagents wrote the run's JSON and ran the quote check before the `Questions` line. For 0.7 the rule asked for the line alone in its command, and runs on the 0.7.0-dev builds reported joining a line to its own step's work as a breach, though each step's time was right. So the rule asks only that nothing follow the line, which is what had gone wrong.

A run prints one line of progress as each step starts, and a portfolio run one as each repo starts, since a full review takes two to five minutes and a portfolio run of ten repos about half an hour, with only tool calls to watch. The line is plain text rather than a command, so it costs no tool call and adds no time a timing row could show. It names the step as the log does, so what the user saw matches the page's rows, and a skipped step keeps the others' numbers, since the run doesn't know at the start which steps will run. Each line comes before its step's first command, and the first right after `start`. Step 2 itself also says to print its line, because on the 0.7.0-dev.1 and dev.2 checks claude.ai reviews put a sentence of their own in place of `Questions (4 of 7)`: the Progress rule is read once at the start, while Step 2's text is read as the step begins.

The quote checker reads the questions from the run's JSON, so Step 4 starts the JSON with them and Step 5 adds the rest. `Verify and recommend` includes writing the questions, and `Build` the rest. Before, Timing said `Build` wrote the JSON while Step 4 already needed it, so where the writing was timed depended on how a run read the two.

A portfolio run reviews its repos one at a time. Each log line closes a step that began at the line before it, and the request count is the account's, so two reviews run side by side can't be told apart: in the first overview logged, two repos' steps were interleaved, and each review's rows took in the other's work, while the overview's own rows gave one repo 356 s and the other 1 s. Running them in turn costs little extra time, since a run's time goes mostly to Claude's own work rather than to waiting on GitHub, and it keeps each repo's rows and the portfolio page's per-repo times true.

### Behaviour evals

The unit tests run the skills' code; they can't notice a rule change that flips a recommendation. The cases in `evals/` do: each gives one repo and the call the skill should make, for a rule that has gone wrong or nearly so in a real run, and each should fail when its rule is cut from the skill. `scripts/evals.sh` runs them with `claude plugin eval`, which also runs each case without the plugin, so the report shows how much of each call comes from the skill rather than from Claude's own sense.

The cases run offline. The eval refuses reads outside a run's workspace, the skill's own mode files included, so `scripts/evals.sh` grants Read on the plugin's `skills/` folder. A case's prompt holds everything `gh` and a clone would return, and tells Claude not to call them: the eval gives each run an empty workspace with no shell unless granted one, and a live repo would change under the case. The prompt asks for the calls as a JSON block, which `regex` graders check, rather than an `llm` judge reading the reply: the expected call is a fixed word, and a regex gives the same verdict every time. A grader checks for something present, never only for something absent: a run without the plugin writes no such JSON, so "no `todo` anywhere" passed it for free and made the plugin's gain look smaller than it was. A check that something is absent matches the JSON it would be absent from, with a lookahead.

Each case was tried with its rule cut out of the skill, and the run without the plugin is the same check taken to the limit. On 2026-11-20 every case failed all three runs without the plugin, though for the triage cases that's partly vocabulary: without the skill there's no `clear` or `review` to use. Cutting one rule's text made some cases fail, such as the unchanged fork's clause in triage's clear delete. Others still passed, because the skill states their rule more than once: the private Findable rule appears in three places, and a fork with commits is kept from clear both by the definition of clear and by how its commits are counted. A cut that leaves a case passing shows the call is held by more than one statement, so a change has to remove every one of them to flip it. That holds for `similar-relations` and `quick-way-in-no-usage`, which pass with their rule cut even after their fixtures were moved closer to the live misses on 2026-11-23. Those misses came in reviews of real repos, under more load than an offline case gives, and the rules added after them say the call outright.

A run reads the skill as a user's would, so it costs a review's tokens, and the suite isn't part of the unit tests. How much to run for each kind of change is in [CLAUDE.md](../CLAUDE.md#tests); these are the reasons. A user only gets a change with a release, so a rule change runs only the cases that guard it, and the run before a release catches a broken case before it ships, at the cost of finding out later than the commit. A case whose rules and text haven't changed since it last passed is left out then, since its run would answer nothing new. The repeat runs and the runs without the plugin answer questions about the version being shipped (does a call hold steady, how much of it comes from the skill), not about one commit, and cost four times as much: about $26 for the full suite of 12 cases on Opus 5.5, against $6 for every case once (2026-11-23). While the plugin's only user is its author, a release can do without those answers. A new case runs on its own, three times with and without the plugin, to show it measures the skill: adding a case changes no rule, so the other cases' runs would answer nothing new. A rewrite of text every case reads runs every case once, since any call could shift. The three `audience-` cases give the same repo with no `for:`, `for:users` and `for:researchers`, and each checks a call the others don't make, so a change that stops the audience reaching a question fails at least one of them. In the full suite of 2026-11-23, each passed every run with the plugin, and without it each failed the one grader the audience decides, in every run: for employers Claude passed the field's undefined terms as Jargon, and for users and researchers it gave no Tone fix about status and support, or about earlier work and citing. The other grader in each passed without the plugin in most runs, as Claude's own reading would, so it shows the audience doesn't break a call that was already right rather than that the skill makes it. The Getting started case runs three times and needs every run to pass, because in the 0.2.4 test runs one repo's Getting started was flagged in one review and passed in the next on the same commit: a rule that leaves too much to judgement shows up as runs that disagree.

### Which model a review needs

The eval cases give no reason to prefer the costlier model. On 2026-11-22, with `--model sonnet`, every case passed three runs out of three but one: `other-people` missed Tone's flag once, as it had on Opus 5.5, so Tone is the call that varies on either model. The Sonnet runs cost about half as much and took longer. But the cases don't cover the calls that most need a stronger model: Hook, Evidence and Jargon on a real README.

A full review of real repos settles it better. On 2026-11-23, on 0.8.0-dev.1, the same portfolio review of three of the user's repos ran in two claude.ai chats, one on Opus 5.5 and one on Sonnet 5.5, in Manual mode at medium effort. They agreed on 19 of the 21 question calls. Two of the differences were gaps in the rules, since closed. Sonnet flagged Facts for upstream links it couldn't open, so a link the session can't open is now no reason to flag: on claude.ai many can't be opened at all, and a flag would mark the repo for the session's limits, though a link the site answers with a 404 is still broken. And the two split on whether a table of each stage's status states the project's status, which it now does. The third difference was one feature call. Each departed from the skill once in a way a reader would see: Opus, unable to read the pins, took them from the previous scorecard, where the rule says to go without, and Sonnet listed pinning as still to do for two pinned repos and logged one repo's steps in one batch. With one run each, Sonnet makes most of the same calls on real READMEs, and Opus keeps closer to the rules where they can be checked. The README recommends Opus 5.5 for a review whose calls the user will act on, and says Sonnet 5.5 works at about half the usage.

## Shipping

### What ships

Everyone a plugin is shared with receives every file in the upload. `scripts/package.sh` zips only the manifest, the skills, the README, the changelog and the licence (`LICENSE` and `NOTICE`), leaving out `docs/`, `tests/` and `scripts/`, which are for working on the plugin, not using it. The README ships, so it links only to files the zip holds, and the notes for working on the plugin are in `docs/README.md` instead; `tests/test_shipped_links.py` checks every relative link in a shipped file.

The changelog ships because a user on claude.ai gets only the zip, and the commit history, written for working on the plugin, isn't in it. Each entry says what changed from the user's side, and is written in the same commit as the version it describes.

### A marketplace pinned to the release

Claude Code installs the plugin from `.claude-plugin/marketplace.json` in this repo. Its one entry is a `github` source naming this repo at the latest release's tag, not `"source": "./"`, which would serve `main`. `main` carries changes between releases, and a marketplace install should match the zip on claude.ai. So the release commit moves the `ref` to the new tag, and the zip leaves the file out, since claude.ai takes the plugin alone.

### The release is published from the tag

Pushing a `vX.Y.Z` tag runs the Release workflow, which publishes the GitHub release, so the zip on it is built from the tagged commit on a clean checkout rather than from whatever a working folder holds. Before it publishes, `scripts/release_notes.py` checks that the tag, `plugin.json`'s version and the marketplace's `ref` agree and that the changelog has the version's entry, since a marketplace `ref` naming a tag with no release behind it would break installs. The tests run again on the tagged commit. The behaviour evals and `claude plugin validate` need a Claude sign-in, so they stay local and run before the tag, and claude.ai takes the zip only by upload, so that step is still the user's.
