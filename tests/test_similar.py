"""Tests for the similar-repo searches in skills/repo-review/SKILL.md (Similar repos).

The script is extracted from the skill as it stands, by its marker 'retry-after', and run
with a stand-in gh that checks its arguments, serves canned responses as `gh api -i` prints
them, and runs the script's own --jq on the rate limit. Run: python3 -m unittest discover tests
"""
import email.utils
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "repo-review" / "SKILL.md"

STAND_IN = r'''import json, subprocess, sys
from pathlib import Path
here = Path(__file__).parent
args = sys.argv[1:]
with open(here / "calls.jsonl", "a") as f:
    f.write(json.dumps(args) + "\n")
if args[:2] == ["api", "rate_limit"]:
    assert args[2] == "--jq", args
    if not (here / "rate_limit.json").exists():
        print("error connecting to api.github.com", file=sys.stderr)
        sys.exit(1)
    print(subprocess.run([JQ, "-r", args[3], str(here / "rate_limit.json")], capture_output=True, text=True, check=True).stdout, end="")
    sys.exit(0)
assert args[:2] == ["api", "-i"], args
assert args[-1].startswith("search/repositories?q=") and args[-1].endswith("&sort=stars&per_page=10"), args
assert args[2:-1] in (["--cache", "24h"], ["--cache", "2s"]), args
queue = json.loads((here / "responses.json").read_text())
if not queue:
    print("stand-in gh: no response left for", args, file=sys.stderr)
    sys.exit(2)
r = queue.pop(0)
(here / "responses.json").write_text(json.dumps(queue))
if "stderr" in r:
    print(r["stderr"], file=sys.stderr)
    sys.exit(1)
print(f"HTTP/2.0 {r['status']} X\r")
for k, v in r["headers"].items():
    print(f"{k}: {v}\r")
print("\r")
print(r["body"])
if "stderr_too" in r:
    print(r["stderr_too"], file=sys.stderr)
sys.exit(0 if r["status"] == 200 else 1)
'''


def script():
    found = [b for b in re.findall(r"```python\n(.*?)\n```", SKILL.read_text(encoding="utf-8"), re.S) if "'retry-after'" in b]
    if len(found) != 1:
        raise ValueError(f"expected one python block containing 'retry-after' in SKILL.md, found {len(found)}")
    return found[0]


def http_date(t):
    return email.utils.formatdate(t, usegmt=True)


def item(name, stars=5, archived=False, topics=("a", "b"), description="Does a thing"):
    return {"full_name": name, "html_url": f"https://github.com/{name}", "stargazers_count": stars,
            "created_at": "2020-01-02T03:04:05Z", "pushed_at": "2026-11-01T00:00:00Z", "archived": archived,
            "topics": list(topics), "description": description}


def ok(items, date=None):
    return {"status": 200, "headers": {"Date": http_date(date or time.time())},
            "body": json.dumps({"total_count": len(items) + 100, "items": items})}


def refused(status, message, date=None, **headers):
    return {"status": status, "headers": {"Date": http_date(date or time.time()), **headers},
            "body": json.dumps({"message": message})}


@unittest.skipUnless(shutil.which("jq"), "jq is needed to stand in for gh's --jq")
class SimilarSearchTest(unittest.TestCase):
    def run_script(self, queries, responses, remaining=30, reset=None):
        """Run the script with the stand-in gh; return its output, the gh calls and the seconds it took.
        With remaining None, the stand-in can't read the rate limit."""
        with tempfile.TemporaryDirectory() as tmp:
            bindir = Path(tmp)
            if remaining is not None:
                (bindir / "rate_limit.json").write_text(json.dumps(
                    {"resources": {"search": {"remaining": remaining, "reset": int(reset or time.time() + 60)}}}))
            (bindir / "responses.json").write_text(json.dumps(responses))
            gh = bindir / "gh"
            gh.write_text(f"#!{sys.executable}\n" + STAND_IN.replace("JQ", repr(shutil.which("jq"))))
            gh.chmod(0o755)
            (bindir / "similar.py").write_text(script())
            env = {**os.environ, "PATH": f"{bindir}:/usr/bin:/bin"}
            started = time.time()
            out = subprocess.run([sys.executable, "-I", str(bindir / "similar.py"), *queries],
                                 env=env, capture_output=True, text=True, check=True).stdout
            took = time.time() - started
            calls = [json.loads(l) for l in (bindir / "calls.jsonl").read_text().splitlines()]
            self.assertEqual(json.loads((bindir / "responses.json").read_text()), [], "every response served")
        return out, [c for c in calls if c[1] == "-i"], took

    def test_each_query_is_searched_through_the_cache_and_its_results_printed(self):
        out, searches, _ = self.run_script(
            ["topic:a+topic:b", "pairs+trading+in:name,description,topics"],
            [ok([item("o/one", 50, topics=("x", "y"), description="Pairs\ttrading,\n  fast")]), ok([item("o/two", 3, archived=True)])])
        self.assertEqual(searches, [
            ["api", "-i", "--cache", "24h", "search/repositories?q=topic:a+topic:b&sort=stars&per_page=10"],
            ["api", "-i", "--cache", "24h", "search/repositories?q=pairs+trading+in:name,description,topics&sort=stars&per_page=10"],
        ])
        lines = out.splitlines()
        self.assertTrue(lines[0].startswith("== topic:a+topic:b\tGitHub "), lines[0])
        self.assertTrue(lines[0].endswith("\t1 of 101"), lines[0])
        self.assertEqual(lines[1].split("\t"), ["o/one", "https://github.com/o/one", "50", "2020-01-02", "2026-11-01", "",
                                                "x,y", "Pairs trading, fast"])
        self.assertEqual(lines[3].split("\t")[5], "archived")
        self.assertTrue(lines[-1].startswith("searches to GitHub: 2, from the cache: 0, oldest answer: "), lines[-1])

    def test_an_answer_from_the_cache_is_no_request_and_gives_its_own_date(self):
        old = time.time() - 3600 * 20
        day = time.strftime("%Y-%m-%d", time.gmtime(old))
        out, _, _ = self.run_script(["topic:a+topic:b", "w+in:name"], [ok([item("o/one")], date=old), ok([item("o/two")])])
        self.assertTrue(out.splitlines()[0].startswith(f"== topic:a+topic:b\tcache {day}\t"))
        self.assertEqual(out.splitlines()[-1], f"searches to GitHub: 1, from the cache: 1, oldest answer: {day}")

    def test_it_waits_for_the_reset_when_no_searches_are_left(self):
        out, searches, took = self.run_script(["topic:a+topic:b"], [ok([item("o/one")])], remaining=0, reset=time.time() + 1)
        self.assertGreaterEqual(took, 1.5)
        self.assertEqual(len(searches), 1)
        self.assertIn("searches to GitHub: 1,", out)

    def test_a_refusal_kept_in_the_cache_is_asked_again_with_a_short_lifetime(self):
        out, searches, _ = self.run_script(
            ["topic:a+topic:b"], [refused(429, "Too many", date=time.time() - 600), ok([item("o/one")])])
        self.assertEqual([s[2:-1] for s in searches], [["--cache", "24h"], ["--cache", "2s"]])
        self.assertIn("\tGitHub ", out.splitlines()[0])
        self.assertEqual(out.splitlines()[-1].split(",")[0], "searches to GitHub: 1")

    def test_a_search_refused_for_the_rate_limit_waits_and_is_asked_again(self):
        out, searches, took = self.run_script(
            ["topic:a+topic:b"],
            [refused(403, "API rate limit exceeded", **{"X-Ratelimit-Remaining": "0", "X-Ratelimit-Reset": str(int(time.time() + 1))}),
             ok([item("o/one")])])
        self.assertEqual([s[2:-1] for s in searches], [["--cache", "24h"], ["--cache", "2s"]])
        self.assertGreaterEqual(took, 2)
        self.assertIn("\tGitHub ", out.splitlines()[0])
        self.assertIn("searches to GitHub: 2,", out)

    def test_a_secondary_limit_waits_for_retry_after(self):
        out, searches, took = self.run_script(
            ["topic:a+topic:b"], [refused(429, "secondary rate limit", **{"Retry-After": "1"}), ok([item("o/one")])])
        self.assertEqual([s[2:-1] for s in searches], [["--cache", "24h"], ["--cache", "2s"]])
        self.assertGreaterEqual(took, 3)

    def test_any_other_refusal_is_reported_with_its_reason_and_not_asked_again(self):
        out, searches, _ = self.run_script(
            ["bad", "topic:a+topic:b"],
            [refused(422, "Validation Failed"), ok([item("o/one")])])
        self.assertEqual(len(searches), 2)
        self.assertEqual(out.splitlines()[0], "== bad\trefused: HTTP 422 Validation Failed")
        self.assertIn("searches to GitHub: 2,", out)

    def test_a_proxy_refusal_without_rate_limit_headers_is_not_asked_again(self):
        out, searches, _ = self.run_script(
            ["topic:a+topic:b"], [refused(403, "This GitHub API path is not available")])
        self.assertEqual(len(searches), 1)
        self.assertIn("refused: HTTP 403 This GitHub API path is not available", out)
        self.assertTrue(out.splitlines()[-1].endswith("oldest answer: none"))

    def test_gh_failing_outright_gives_its_reason_and_counts_no_search(self):
        out, searches, _ = self.run_script(
            ["topic:a+topic:b", "w+in:name"],
            [{"stderr": "error connecting to api.github.com"}, ok([item("o/one")])])
        self.assertEqual(len(searches), 2)
        self.assertEqual(out.splitlines()[0], "== topic:a+topic:b\trefused: HTTP ? error connecting to api.github.com")
        self.assertIn("searches to GitHub: 1,", out)

    def test_an_answer_that_is_not_json_is_refused_and_the_next_query_still_runs(self):
        html = {"status": 200, "headers": {"Date": http_date(time.time())}, "body": "<html>unicorn</html>"}
        no_items = {"status": 200, "headers": {"Date": http_date(time.time())}, "body": json.dumps({"total_count": 0})}
        out, searches, _ = self.run_script(["a", "b", "c"], [html, no_items, ok([item("o/one")])])
        lines = out.splitlines()
        self.assertEqual(lines[0], "== a\trefused: HTTP 200 unreadable answer")
        self.assertEqual(lines[1], "== b\trefused: HTTP 200 unreadable answer")
        self.assertTrue(lines[2].startswith("== c\tGitHub "))
        self.assertIn("searches to GitHub: 3,", out)

    def test_a_refusal_whose_body_is_not_json_gives_gh_s_reason(self):
        gateway = {"status": 502, "headers": {"Date": http_date(time.time())}, "body": "<html>Bad Gateway</html>",
                   "stderr_too": "gh: HTTP 502: Bad Gateway"}
        out, _, _ = self.run_script(["topic:a+topic:b"], [gateway])
        self.assertEqual(out.splitlines()[0], "== topic:a+topic:b\trefused: HTTP 502 gh: HTTP 502: Bad Gateway")

    def test_a_rate_limit_that_cannot_be_read_does_not_stop_the_search(self):
        out, searches, took = self.run_script(["topic:a+topic:b"], [ok([item("o/one")])], remaining=None)
        self.assertEqual(len(searches), 1)
        self.assertLess(took, 2)
        self.assertIn("searches to GitHub: 1,", out)


if __name__ == "__main__":
    unittest.main()
