"""Tests for skills/person: the repo listing, a fork's parent, and the commands that say who maintains a repo.

The gh commands run with a stand-in gh that checks each call's path against the responses
the test serves and applies the command's own --jq, as gh does (each page in turn with
--paginate). The git commands run as written against a local repo served over file://, in
sh and in zsh. Run: python3 -m unittest discover tests
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_git_routes import GIT_ENV, git, new_repo  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent / "skills" / "person" / "SKILL.md"

# A stand-in gh: `gh api [--paginate] PATH --jq EXPR`. It serves each PATH from responses.json
# (a list of pages with --paginate, one response without) and refuses any other call.
GH = """#!/usr/bin/env python3
import json, os, subprocess, sys
args = sys.argv[1:]
responses = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "responses.json")))
paginate = len(args) == 5 and args[1] == "--paginate"
if paginate:
    args = [args[0]] + args[2:]
if len(args) != 4 or args[0] != "api" or args[2] != "--jq" or args[1] not in responses:
    sys.exit("unexpected: " + " ".join(sys.argv[1:]))
pages = responses[args[1]] if paginate else [responses[args[1]]]
for page in pages:
    out = subprocess.run([os.environ["JQ"], "-r", args[3]], input=json.dumps(page), capture_output=True, text=True)
    sys.stdout.write(out.stdout)
    if out.returncode:
        sys.exit(out.stderr)
"""


def block(marker):
    """The one sh block in the skill that contains the marker."""
    found = [b for b in re.findall(r"```sh\n(.*?)\n```", SKILL.read_text(encoding="utf-8"), re.S) if marker in b]
    if len(found) != 1:
        raise ValueError(f"expected one sh block containing {marker!r} in SKILL.md, found {len(found)}")
    return found[0]


@unittest.skipUnless(shutil.which("jq"), "jq is needed to stand in for gh's --jq")
class GhCommandsTest(unittest.TestCase):
    def run_block(self, marker, responses, shell="sh", **names):
        script = block(marker)
        for placeholder, value in names.items():
            script = script.replace(placeholder, value)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "responses.json").write_text(json.dumps(responses))
            gh = Path(tmp) / "gh"
            gh.write_text(GH)
            gh.chmod(0o755)
            env = {**os.environ, "PATH": f"{tmp}:/usr/bin:/bin", "JQ": shutil.which("jq")}
            out = subprocess.run([shell, "-c", script], cwd=tmp, env=env, capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, out.stderr)
            files = {p.name: p.read_text() for p in Path(tmp).iterdir() if p.suffix == ".tsv"}
        return out.stdout, files

    def test_the_repo_listing_reads_every_page_forks_included(self):
        def repo(name, stars, fork=False, archived=False, description=None):
            return {"full_name": name, "stargazers_count": stars, "fork": fork, "archived": archived,
                    "pushed_at": "2026-11-25T12:00:00Z", "description": description}
        pages = [{"total_count": 3, "items": [repo("someone/big", 1011, description="Exchange calendars"),
                                              repo("someone/fork", 690, fork=True)]},
                 {"total_count": 3, "items": [repo("someone/old", 2, archived=True)]}]
        out, files = self.run_block("search/repositories?q=user:LOGIN", {
            "search/repositories?q=user:someone+fork:true&sort=stars&per_page=100": pages}, LOGIN="someone")
        self.assertEqual([l.split("\t") for l in files["repos-someone.tsv"].splitlines()], [
            ["1011", "someone/big", "false", "false", "2026-11-25", "Exchange calendars"],
            ["690", "someone/fork", "true", "false", "2026-11-25", ""],
            ["2", "someone/old", "false", "true", "2026-11-25", ""],
        ])
        self.assertEqual([l.split() for l in out.splitlines()], [["2", "false"], ["1", "true"]])

    def test_a_fork_names_its_parent_and_whether_it_is_archived(self):
        out, _ = self.run_block(".parent.full_name", {"repos/someone/fork": {
            "full_name": "someone/fork", "parent": {"full_name": "upstream/calendars", "archived": True,
                                                    "stargazers_count": 662, "pushed_at": "2023-07-17T00:25:53Z"}}},
                                **{"OWNER/FORK": "someone/fork"})
        self.assertEqual(out.splitlines(), ["someone/fork\tupstream/calendars\ttrue\t662\t2023-07-17"])

    def contributors_responses(self, contributors, latest):
        responses = {"repos/host/lib/contributors?per_page=100": contributors}
        for login, date in latest.items():
            responses[f"repos/host/lib/commits?author={login}&per_page=1"] = (
                [{"commit": {"author": {"date": f"{date}T10:00:00Z"}}}] if date else [])
        return responses

    def test_the_top_five_contributors_and_the_person_each_with_their_latest_commit(self):
        people = [("maint", 190), ("dependabot[bot]", 53), ("host", 64), ("a", 61), ("b", 54), ("c", 38), ("d", 20)]
        contributors = [{"login": l, "contributions": n, "type": "Bot" if l.endswith("[bot]") else "User"} for l, n in people]
        latest = {"maint": "2026-11-25", "host": "2022-02-16", "a": "2026-08-09", "b": "2019-11-08", "c": None}
        for shell in ("sh", "zsh") if shutil.which("zsh") else ("sh",):
            out, _ = self.run_block("contributors?per_page=100", self.contributors_responses(contributors, latest),
                                    shell=shell, **{"OWNER/REPO": "host/lib", "LOGIN": "host"})
            self.assertEqual([l.split("\t") for l in out.splitlines()], [
                ["maint", "190", "2026-11-25", "-"], ["host", "64", "2022-02-16", "-"], ["a", "61", "2026-08-09", "-"],
                ["b", "54", "2019-11-08", "-"], ["c", "38", "none", "-"]], shell)

    def test_the_person_is_listed_with_0_when_not_among_the_contributors(self):
        contributors = [{"login": "maint", "contributions": 9, "type": "User"}]
        out, _ = self.run_block("contributors?per_page=100", self.contributors_responses(
            contributors, {"maint": "2026-11-25", "Host": None}), **{"OWNER/REPO": "host/lib", "LOGIN": "Host"})
        self.assertEqual([l.split("\t") for l in out.splitlines()], [["maint", "9", "2026-11-25", "-"], ["Host", "0", "none", "-"]])

    def test_a_coding_agent_s_login_is_marked_agent(self):
        contributors = [{"login": "maint", "contributions": 185, "type": "User"}, {"login": "claude", "contributions": 24, "type": "User"},
                        {"login": "Copilot", "contributions": 3, "type": "User"}, {"login": "claudette", "contributions": 2, "type": "User"}]
        out, _ = self.run_block("contributors?per_page=100", self.contributors_responses(
            contributors, {"maint": "2026-11-25", "claude": "2026-11-27", "Copilot": "2026-11-01", "claudette": "2026-10-01"}),
            **{"OWNER/REPO": "host/lib", "LOGIN": "maint"})
        self.assertEqual([[l.split("\t")[0], l.split("\t")[3]] for l in out.splitlines()],
                         [["maint", "-"], ["claude", "agent"], ["Copilot", "agent"], ["claudette", "-"]])

    def test_the_person_below_the_top_five_is_found_whatever_the_case(self):
        contributors = [{"login": f"u{i}", "contributions": 100 - i, "type": "User"} for i in range(6)]
        contributors.append({"login": "Host", "contributions": 3, "type": "User"})
        latest = {f"u{i}": "2026-01-01" for i in range(5)} | {"Host": "2020-10-27"}
        out, _ = self.run_block("contributors?per_page=100", self.contributors_responses(contributors, latest),
                                **{"OWNER/REPO": "host/lib", "LOGIN": "host"})
        self.assertEqual([l.split("\t")[0] for l in out.splitlines()], ["u0", "u1", "u2", "u3", "u4", "Host"])

    def test_the_ten_most_recently_merged_pull_requests_with_who_merged_each(self):
        closed = [{"number": n, "merged_at": f"2026-{m:02}-01T10:00:00Z" if m else None} for n, m in
                  [(40, 11), (39, None), (38, 10), (37, 9), (36, 8), (35, 7), (34, 6), (33, 5), (32, 4), (31, 3), (30, 2), (29, 1)]]
        closed[0], closed[2] = closed[2], closed[0]  # sorted by update, not by merge
        responses = {"repos/host/lib/pulls?state=closed&sort=updated&direction=desc&per_page=50": closed,
                     "repos/host/lib/releases?per_page=1": [{"tag_name": "v5.7.0", "published_at": "2026-11-26T08:00:00Z"}]}
        for pr in closed:
            if pr["merged_at"]:
                responses[f"repos/host/lib/pulls/{pr['number']}"] = {
                    "number": pr["number"], "merged_at": pr["merged_at"], "user": {"login": f"author{pr['number']}"},
                    "merged_by": None if pr["number"] == 33 else {"login": "maint"}}
        out, _ = self.run_block("pulls?state=closed", responses, **{"OWNER/REPO": "host/lib"})
        rows = [l.split("\t") for l in out.splitlines()]
        self.assertEqual([r[0] for r in rows[:-1]], ["40", "38", "37", "36", "35", "34", "33", "32", "31", "30"])
        self.assertEqual(rows[0], ["40", "2026-11-01", "author40", "maint"])
        self.assertEqual(rows[6], ["33", "2026-05-01", "author33", "unknown"])
        self.assertEqual(rows[-1], ["release", "v5.7.0", "2026-11-26"])

    def test_a_repo_with_no_releases_prints_no_release_line(self):
        out, _ = self.run_block("pulls?state=closed", {
            "repos/host/lib/pulls?state=closed&sort=updated&direction=desc&per_page=50": [],
            "repos/host/lib/releases?per_page=1": []}, **{"OWNER/REPO": "host/lib"})
        self.assertEqual(out, "")


@unittest.skipUnless(shutil.which("git"), "git is needed")
class GitRouteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = new_repo(self.tmp / "lib", "main")
        self.work = self.tmp / "work"
        self.work.mkdir()
        self.n = 0

    def commit(self, author, date, message="Change", committer=None):
        self.n += 1
        (self.repo / "f.txt").write_text(f"{self.n}\n")
        git(self.repo, "add", "f.txt")
        env_committer = committer or author
        subprocess.run(["git", "-C", str(self.repo), "commit", "-q", "-m", message], check=True, env={
            **GIT_ENV, "GIT_AUTHOR_NAME": author, "GIT_AUTHOR_EMAIL": "a@x.example",
            "GIT_COMMITTER_NAME": env_committer, "GIT_COMMITTER_EMAIL": "c@x.example",
            "GIT_AUTHOR_DATE": f"{date}T10:00:00Z", "GIT_COMMITTER_DATE": f"{date}T10:00:00Z"})

    def run_block(self, shell="sh"):
        script = (block("--first-parent").replace("https://github.com/OWNER/REPO.git", f"file://{self.repo}")
                  .replace("REPO", "lib"))
        out = subprocess.run([shell, "-c", script], cwd=self.work, env=GIT_ENV, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        lines = out.stdout.splitlines()
        i = lines.index("landed")
        return [l.split("\t") for l in lines[:i]], [l.split("\t") for l in lines[i + 1:]]

    def test_counts_each_author_s_commits_and_says_who_landed_the_recent_ones(self):
        self.commit("Host", "2022-02-15")
        self.commit("Host", "2022-02-16")
        self.commit("Maint", "2026-08-01")
        self.commit("dependabot[bot]", "2026-09-01", "Bump a", committer="GitHub")
        self.commit("Contributor", "2026-10-01", "Fix a holiday", committer="Maint")
        self.commit("Contributor", "2026-10-02", "Fix another (#12)", committer="GitHub")
        self.commit("Maint", "2026-11-01")
        self.commit("Maint", "2026-11-25", "Merge pull request #13 from contributor/fix", committer="GitHub")
        for shell in ("sh", "zsh") if shutil.which("zsh") else ("sh",):
            authors, landed = self.run_block(shell)
            self.assertEqual(authors, [["3", "Maint", "2026-11-25", "-"], ["2", "Host", "2022-02-16", "-"], ["2", "Contributor", "2026-10-02", "-"]], shell)
            self.assertEqual(landed[:4], [["2026-11-25", "Maint", "Maint"], ["2026-11-01", "Maint", "Maint"],
                                          ["2026-10-02", "Contributor", "unknown"], ["2026-10-01", "Contributor", "Maint"]], shell)
            self.assertEqual(len(landed), 8, shell)

    def test_an_agent_s_commits_are_marked_and_count_to_whoever_landed_them(self):
        self.commit("Maint", "2026-11-20")
        self.commit("Claude", "2026-11-25", "Add a calendar", committer="Maint")
        self.commit("Claude", "2026-11-26", "Fix a holiday", committer="Maint")
        self.commit("Claude", "2026-11-27", "Pushed by the agent itself", committer="Claude")
        authors, landed = self.run_block()
        self.assertEqual(authors, [["3", "Claude", "2026-11-27", "agent"], ["1", "Maint", "2026-11-20", "-"]])
        self.assertEqual(landed, [["2026-11-27", "Claude", "unknown"], ["2026-11-26", "Claude", "Maint"],
                                  ["2026-11-25", "Claude", "Maint"], ["2026-11-20", "Maint", "Maint"]])

    def test_lists_at_most_15_landed_commits_and_eight_authors(self):
        for i in range(20):
            self.commit(f"Author{i:02}", f"2026-01-{i + 1:02}")
        self.commit("Author00", "2026-02-01")
        authors, landed = self.run_block()
        self.assertEqual(len(authors), 8)
        self.assertEqual(authors[0], ["2", "Author00", "2026-02-01", "-"])
        self.assertEqual(len(landed), 15)
        self.assertNotIn("@", "\n".join("\t".join(r) for r in authors + landed))


if __name__ == "__main__":
    unittest.main()
