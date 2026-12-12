# Backlog

Ideas for the plugin, grouped by the release they're meant for and in order within each group. Each says why it's worth doing and what done looks like; one with no other test is done when the change is made and the tests pass. Anything not yet checked against its source is marked **unverified**.

## Summary

| Item | Release | Kind | Size | Status |
|---|---|---|---|---|
| [The GitHub connector on claude.ai](#the-github-connector-on-claudeai) | 0.14.0 | Route | S | todo |
| [Similar repos within the search limit](#similar-repos-within-the-search-limit) | 0.14.0 | Rate limit | S | todo |
| [Links between the pages](#links-between-the-pages) | Later | Pages | M | todo |
| [Benchmark against good practice](#benchmark-against-good-practice) | Later | Scorecard panel | L | todo |
| [Launch drafts](#launch-drafts) | Later | New skill | M | todo |
| [Traffic history](#traffic-history) | Waiting on time | New skill and scheduled task | M | in progress |

Sizes: S is an hour or two, M is a session, L is several sessions. Change Status to `in progress` when work starts. How to close an item is in the working agreement in [CLAUDE.md](../CLAUDE.md#working-agreement).

## Next

The next releases, under their versions, in the order to do them.

### 0.14.0

#### The GitHub connector on claude.ai

A claude.ai session's `gh` reads only the repos attached to it, so a first triage there attaches every fork to read its parent, one approval each past what Auto mode lets through. The claude.ai GitHub connector reads other owners' public repos without attaching them: by 2026-11-23 its repo tools answered on claude.ai (`docs/github-facts.md`, "The GitHub connector"). It can't see private repos, has none of stargazers, traffic, forks or pins, returns authors' email addresses and can write, so no skill uses it yet.

Decide whether a skill should read through it on claude.ai, and for which reads: forks' parents first. A skill that uses it keeps the email addresses out of everything it writes and calls none of its write tools.

**Done when** `docs/design.md` records the decision and its reason, and, if it's yes, a first triage on claude.ai reads its forks' parents through the connector, attaching fewer repos than it does today.

#### Similar repos within the search limit

Search allows 30 requests a minute (`docs/github-facts.md`), and Similar repos makes one per pair of specific topics and one by words, for every repo in a portfolio run. When a search is refused, the step says so in the panel's `note` and goes on with what it found, so a portfolio run past the limit loses similar repos without anyone choosing to. `gh api rate_limit` costs no request and gives `resources.search.remaining` and `reset`, so the step can wait for the reset, under a minute, before a search that would be refused.

`gh api --cache DURATION` would also save repeated searches: the same topic pair across a portfolio's repos, and the same-day re-run after the user's fixes. A fix that changes the topics or the description changes the query, so it misses the cache. In Claude Code with gh 2.106.1 on 2026-12-12, a repeated search answered from the cache without lowering `search.remaining`, and one changed parameter made a fresh request. On claude.ai, whose `gh` was 2.89.0, `--cache` is **unverified**, and each chat starts a fresh VM, so it can help only within one run. A cached result's stars and `pushed_at` can be as old as the cache, so the panel's `asOf` would need the response's date, not the run's; whether a cached response's `Date` header gives it is **unverified**.

**Done when** Similar repos reads `search.remaining` before each search and waits for `reset` when it's 0, rather than dropping the search; caches its searches, with the lifetime and the search count's handling of cache hits recorded in `docs/design.md`; and `docs/github-facts.md` records how `--cache` behaves in Claude Code and on claude.ai. A test with a stand-in `gh` covers the wait.

## Later

Bigger features, in the order to do them. Launch drafts comes last because it needs several weeks of referrers from Traffic history.

### Links between the pages

Each scorecard, the quick review, the triage page, the portfolio page and Traffic history are separate artifacts found by title. Only the portfolio page links to scorecards, and a scorecard's Outcomes panel links Traffic history. Quick and triage rows could link to a repo's scorecard when one exists, and a scorecard's header to the latest quick review, triage and portfolio page, from one listing of the user's artifacts. In Claude Code that listing can stop at the 50 most recently updated artifacts (`docs/github-facts.md`), so a page that finds no link for a page it names says one may exist, as a review's footer does.

**Done when** each page links to the others it names, and a template test covers each link.

### Benchmark against good practice

The review checks the page, not the engineering. A visitor who opens `pyproject.toml` or the CI workflow judges the craft too, and nothing checks it today: the manifest, CI workflow and licence are read only to confirm facts on the page.

Add a **Practice** panel to the scorecard: a checklist of `done`, `todo` and `n/a`, each with its evidence, kept apart from the seven questions so it doesn't blur them. Its `todo` items join the fix prompt. It also feeds into Getting started, Tone and the feature call.

- **Common to every repo**: a README with what it is, how to install and run it, and the result; a licence (already checked under Getting started, so the panel only refers to that finding); tests, and CI that runs them on every push; a CI badge only when the badge is accurate; tagged releases and a changelog when it's versioned; CONTRIBUTING and issue templates only when it invites contributions. GitHub's community profile (`gh api repos/OWNER/REPO/community/profile`) reports most of the files and a health percentage.
- **One profile per ecosystem**, detected from the manifest and kept in its own file (`skills/repo-review/practice/python.md` and so on), so a profile can be updated without touching the skill. For Python:
  - `pyproject.toml` with standard project metadata, including `requires-python`;
  - one tool chain used throughout, with a lockfile committed; uv is the default suggestion for an active repo;
  - lint and format configuration (for example ruff);
  - type checking when the code is typed;
  - a test runner that CI runs;
  - dependency licences read from each dependency's own metadata, flagging any copyleft or non-commercial terms that conflict with the repo's licence.

  JavaScript and TypeScript, then Elixir, would follow.
- **Judged against the repo's era and action**: an archived 2017 repo isn't marked down for 2017 tooling. For archive, only "says how to run it, or that it no longer runs" applies, as in the checklist before archiving.
- **Standards over fashion**: mark missing standard pieces (no `pyproject.toml`, no lockfile, tests CI doesn't run) as `todo`. Suggest uv, but don't mark down a repo that uses another current tool consistently.
- Each profile carries the date it was last reviewed, since good practice moves quickly.

**Done when** a review of a Python repo with a `pyproject.toml` and CI shows a Practice panel whose items match those files, with evidence for each, and `tests/` holds small fixture repos with known Practice results, one per profile, so a change to a profile can't silently break it.

### Launch drafts

When the review says publish or feature, draft the announcement: where it fits, and a post for each place, in the house style. It drafts only: posting is the user's call. It comes after Traffic history, which needs several weeks of referrers before it can show which places brought visitors.

**Done when**, for one repo recommended for featuring, it drafts posts for at least two places, each with the reason it fits (from the repo's referrers or where similar repos are discussed).

## Waiting on time

Started, and waiting on a date before it can close.

### Traffic history

The `traffic` skill has shipped. By 2026-11-29 the page held four snapshots, all saved by hand, once six that changed nothing it showed were deleted: one of them includes the organisations' repos, and none has CI jobs or release downloads yet.

The weekly snapshot now runs as a scheduled task in the Claude desktop app, not on claude.ai. Claude Code's `gh` reads every repo the user can push to, the organisations' included, without attaching any, while a claude.ai task reads only the repos attached in the chat that created it. The desktop task runs only while the app is open, and a missed run happens at the next launch. Its prompt passes the same `orgs:` words as the snapshot that included them. The claude.ai task is to be deleted, so that each week saves one snapshot.

**Done when** two weekly snapshots taken by the desktop task on its schedule hold every public repo, the organisations' included, with CI jobs and downloads charted on the page.
