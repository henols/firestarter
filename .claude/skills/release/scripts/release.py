#!/usr/bin/env python3
"""Release firestarter_app or firestarter_fw: compute the next tag, check, push, watch, verify.

    release.py <app|fw> <pre|regular|minor|major>                 # dry run: checks + PLAN
    release.py <app|fw> <type> --yes --expect <VERSION>           # publish
    release.py --selftest                                         # offline tests

The tag is the version (RELEASING.md section 1). A pushed tag PUBLISHES, and a PyPI
version can never be reused, so the dry run is the default and --yes needs --expect
to name the exact version the operator confirmed.

The meta repository is never tagged or released here (CLAUDE.md, Release Hazards).
Stdlib only. This is the one release tool for both sub-repos.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
META_GH = "henols/firestarter"

REPOS = {
    "app": {
        "sub": "firestarter_app",
        "gh": "henols/firestarter_app",
        "pypi": "firestarter",
        "assets": [r"\.whl$", r"\.tar\.gz$"],
        "frame": "firestarter/command_frame.py",
    },
    "fw": {
        "sub": "firestarter_fw",
        "gh": "henols/firestarter_fw",
        "pypi": None,
        "assets": [r"^firestarter_leonardo\.hex$", r"^firestarter_uno\.hex$",
                   r"^firestarter_uno328pb\.hex$"],
        # Only a pre-release builds the PY32 (MicroPetal) image.
        "pre_assets": [r"^firestarter_micropetal\.hex$"],
        "frame": "include/command_frame.h",
    },
}
TYPES = ("pre", "regular", "minor", "major")

TAG_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:(b|rc)(\d+))?$")
PHASE = {"b": 0, "rc": 1, None: 2}


# --- versions -----------------------------------------------------------------

def parse(tag):
    m = TAG_RE.match(tag)
    if not m:
        return None
    x, y, z, pre, n = m.groups()
    return int(x), int(y), int(z), pre, int(n) if n else 0


def sort_key(tag):
    # PEP 440 order for this grammar: 3.1.0b8 < 3.1.0rc1 < 3.1.0 < 3.1.1b1.
    x, y, z, pre, n = parse(tag)
    return x, y, z, PHASE[pre], n


def fmt(x, y, z, pre=None, n=0):
    return f"{x}.{y}.{z}{pre}{n}" if pre else f"{x}.{y}.{z}"


def next_version(latest, kind):
    """The next tag after `latest` for one of TYPES. See SKILL.md for the table."""
    x, y, z, pre, n = parse(latest)
    if kind == "pre":
        return fmt(x, y, z, pre, n + 1) if pre else fmt(x, y, z + 1, "b", 1)
    if kind == "regular":
        return fmt(x, y, z) if pre else fmt(x, y, z + 1)
    if kind == "minor":
        return fmt(x, y + 1, 0, "b", 1)
    if kind == "major":
        return fmt(x + 1, 0, 0, "b", 1)
    raise ValueError(kind)


# --- shell --------------------------------------------------------------------

def run(cmd, cwd=None, check=True):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    if check and p.returncode != 0:
        raise SystemExit(f"error: {' '.join(cmd)}\n{p.stderr.strip() or p.stdout.strip()}")
    return p.stdout.strip()


def gh_json(args):
    return json.loads(run(["gh", *args]) or "null")


def meta_root():
    root = Path(run(["git", "-C", str(SCRIPT_DIR), "rev-parse", "--show-toplevel"]))
    for r in REPOS.values():
        if not (root / r["sub"] / ".git").exists():
            raise SystemExit(f"error: {root / r['sub']} is not checked out "
                             "(run from the main meta checkout, not a worktree)")
    return root


def remote_tags(path):
    """{tag: commit sha} for every release-shaped tag on origin (peeled)."""
    tags = {}
    for line in run(["git", "-C", str(path), "ls-remote", "--tags", "origin"]).splitlines():
        sha, ref = line.split("\t")
        name = ref.removeprefix("refs/tags/")
        peeled = name.endswith("^{}")
        name = name.removesuffix("^{}")
        if parse(name) and (peeled or name not in tags):
            tags[name] = sha
    return tags


# --- checks -------------------------------------------------------------------

class Report:
    def __init__(self):
        self.fails = 0

    def __call__(self, level, msg):
        if level == "FAIL":
            self.fails += 1
        print(f"  {level:<4} {msg}")


FLOOR_RES = (
    re.compile(r'^#define CF_MIN_FEATURE "(\d+)\.(\d+)"$', re.MULTILINE),
    re.compile(r"^MIN_FEATURE = \((\d+), (\d+)\)$", re.MULTILINE),
)


def frame_floor(text):
    """(major, minor) of the binary-frame floor in a generated command_frame file, or None.

    A tree without the frame (the 3.2 JSON line) has no floor. release.yml in
    both sub-repos refuses a tag below the floor, so a tag below it on main
    would be pushed and then refused, and stay behind as a junk tag.
    """
    for pattern in FLOOR_RES:
        m = pattern.search(text or "")
        if m:
            return int(m.group(1)), int(m.group(2))
    return None


def promotable_betas(tags, sha, version):
    """The pre-release tags of `version` (for 3.3.5: 3.3.5bN, 3.3.5rcN) on commit `sha`."""
    base = parse(version)[:3]
    return [t for t, s in tags.items() if s == sha and parse(t)[3] and parse(t)[:3] == base]


def plan(name, kind, root):
    r = REPOS[name]
    path = root / r["sub"]
    branch = "main"
    run(["git", "-C", str(path), "fetch", "--quiet", "origin", branch])
    sha = run(["git", "-C", str(path), "rev-parse", f"origin/{branch}"])
    subject = run(["git", "-C", str(path), "log", "-1", "--format=%h %s", sha])
    tags = remote_tags(path)
    latest = max(tags, key=sort_key)
    version = next_version(latest, kind)
    stable = parse(version)[3] is None
    say = Report()

    print(f"{r['sub']}: latest tag {latest} -> {version} ({'stable' if stable else 'pre-release'})")
    print(f"  target origin/{branch} {subject}")
    since = run(["git", "-C", str(path), "log", "--first-parent", "--format=%h %s",
                 f"{tags[latest]}..{sha}"]).splitlines()
    print(f"  changes since {latest}: {len(since)} commit(s) on {branch}")
    for commit in since[:10]:
        print(f"    {commit}")
    if len(since) > 10:
        print(f"    … {len(since) - 10} more")

    if not since and not stable:
        say("WARN", f"{branch} has nothing new since {latest}; {version} would publish the same code")
    if version in tags:
        say("FAIL", f"tag {version} already exists on origin")
    elif run(["git", "-C", str(path), "tag", "--list", version]):
        say("FAIL", f"a local tag {version} exists that origin does not have; "
                    f"remove it: git -C {path} tag -d {version}")
    else:
        say("ok", f"tag {version} is free")
    if all(sort_key(version) > sort_key(t) for t in tags):
        say("ok", f"{version} sorts above every release tag")
    else:
        say("FAIL", f"{version} does not sort above {latest}")

    frame_text = run(["git", "-C", str(path), "show", f"{sha}:{r['frame']}"], check=False)
    floor = frame_floor(frame_text)
    if frame_text and floor is None:
        say("FAIL", f"cannot read the binary-frame floor from {r['frame']} at {sha[:12]}; "
                    f"release.yml would refuse the tag")
    elif floor and parse(version)[:2] < floor:
        say("FAIL", f"{version} is below {floor[0]}.{floor[1]}, the binary-frame floor on {branch}; "
                    f"release.yml would refuse the tag. Start the line with 'minor'")
    elif floor:
        say("ok", f"{version} is at or above the binary-frame floor {floor[0]}.{floor[1]}")

    runs = gh_json(["run", "list", "-R", r["gh"], "--commit", sha, "--limit", "50",
                    "--json", "workflowName,headBranch,status,conclusion"]) or []
    ci = [x for x in runs if x["headBranch"] == branch]
    bad = [x for x in ci if x["status"] != "completed"
           or x["conclusion"] not in ("success", "skipped", "neutral")]
    if not ci:
        say("WARN", f"no CI run on {branch} for this commit (build.yml skips doc-only commits)")
    elif bad:
        say("FAIL", "CI not green: " + ", ".join(
            f"{x['workflowName']} {x['conclusion'] or x['status']}" for x in bad))
    else:
        say("ok", "CI green: " + ", ".join(sorted({x["workflowName"] for x in ci})))

    if stable:
        pres = promotable_betas(tags, sha, version)
        if pres:
            say("ok", f"pre-release {max(pres, key=sort_key)} is on the same commit")
        else:
            say("FAIL", f"no pre-release of {version} on this commit; release it as 'pre' and "
                        "test it first (RELEASING.md 2.1)")
        state, current = meta_gitlink_state(name, sha, root)
        if state == "move":
            say("ok", "after the release: a meta PR moves the gitlink")
        else:
            say("ok", meta_gitlink_note(state, r["sub"], current))
    else:
        say("ok", "pre-release: no meta follow-up")

    if kind in ("minor", "major"):
        other = REPOS["fw" if name == "app" else "app"]
        o = max(remote_tags(root / other["sub"]), key=sort_key)
        x, y = parse(version)[:2]
        if parse(o)[:2] != (x, y):
            say("WARN", f"{other['sub']} is on {o}; CLI and firmware must share X.Y "
                        f"({x}.{y}) before the line goes stable")

    return version, sha, stable, say.fails


# --- publish ------------------------------------------------------------------

def watch(r, version):
    run_id = None
    for _ in range(12):
        runs = gh_json(["run", "list", "-R", r["gh"], "--workflow", "release.yml",
                        "--limit", "10", "--json", "databaseId,headBranch"]) or []
        run_id = next((x["databaseId"] for x in runs if x["headBranch"] == version), None)
        if run_id:
            break
        time.sleep(5)
    if not run_id:
        print(f"  WARN release run not found; follow it: gh run list -R {r['gh']} --workflow release.yml")
        return None
    print(f"  release run https://github.com/{r['gh']}/actions/runs/{run_id}")
    last = None
    deadline = time.time() + 45 * 60
    while time.time() < deadline:
        v = gh_json(["run", "view", str(run_id), "-R", r["gh"], "--json", "status,conclusion"])
        state = v["conclusion"] or v["status"]
        if state != last:
            print(f"  {time.strftime('%H:%M:%S')} {state}", flush=True)
            last = state
        if v["status"] == "completed":
            return v["conclusion"] == "success"
        time.sleep(20)
    print("  WARN gave up watching after 45 min; the run continues")
    return None


def verify(r, version, stable):
    ok = True
    rel = None
    for _ in range(6):
        p = subprocess.run(["gh", "release", "view", version, "-R", r["gh"],
                            "--json", "isPrerelease,isDraft,assets,url"],
                           capture_output=True, text=True, check=False)
        if p.returncode == 0:
            rel = json.loads(p.stdout)
            break
        time.sleep(10)
    if not rel:
        print(f"  FAIL no GitHub release {version}")
        return False
    names = [a["name"] for a in rel["assets"]]
    if rel["isPrerelease"] == stable or rel["isDraft"]:
        print(f"  FAIL release flags: prerelease={rel['isPrerelease']} draft={rel['isDraft']}")
        ok = False
    want = r["assets"] + ([] if stable else r.get("pre_assets", []))
    missing = [p for p in want if not any(re.search(p, n) for n in names)]
    if missing:
        print(f"  FAIL assets missing: {missing} (have {names})")
        ok = False
    else:
        print(f"  ok   GitHub release {rel['url']} ({len(names)} assets)")
    if r["pypi"]:
        url = f"https://pypi.org/pypi/{r['pypi']}/{version}/json"
        for _ in range(12):
            try:
                urllib.request.urlopen(url, timeout=20).close()
                print(f"  ok   PyPI {r['pypi']}=={version}")
                break
            except (urllib.error.URLError, TimeoutError):
                time.sleep(15)
        else:
            print(f"  FAIL PyPI has no {r['pypi']}=={version} after 3 min")
            ok = False
    return ok


def meta_gitlink_state(name, sha, root):
    """How meta origin/main points the gitlink of `name`, against the release commit `sha`.

    Returns "same" when it points at `sha`, "later" when it points at a commit that
    contains `sha`, and "move" otherwise."""
    r = REPOS[name]
    run(["git", "-C", str(root), "fetch", "--quiet", "origin", "main"])
    entry = run(["git", "-C", str(root), "ls-tree", "origin/main", r["sub"]]).split()
    current = entry[2] if len(entry) >= 3 else None
    if not current:
        return "move", current
    path = str(root / r["sub"])
    run(["git", "-C", path, "fetch", "--quiet", "origin", current], check=False)
    ancestor = subprocess.run(["git", "-C", path, "merge-base", "--is-ancestor", sha, current],
                              capture_output=True, check=False).returncode == 0
    return gitlink_decision(current, sha, ancestor), current


def gitlink_decision(current, sha, sha_in_current):
    """Gives "same", "later" or "move" (see meta_gitlink_state). Only "move" needs a meta PR."""
    if current == sha:
        return "same"
    if current and sha_in_current:
        return "later"
    return "move"


def meta_gitlink_note(state, sub, current):
    if state == "same":
        return f"meta main already points the {sub} gitlink at this commit: no meta PR"
    return (f"meta main points the {sub} gitlink at {current[:7]}, a later commit "
            "that contains this one: no meta PR")


def meta_followup(name, version, sha, root):
    r = REPOS[name]
    state, current = meta_gitlink_state(name, sha, root)
    if state != "move":
        print(f"  ok   {meta_gitlink_note(state, r['sub'], current)}")
        return
    branch = f"chore/release-{name}-{version}"
    if run(["git", "-C", str(root), "ls-remote", "--heads", "origin", branch]):
        raise SystemExit(f"error: branch {branch} already exists on origin")
    run(["git", "-C", str(root), "fetch", "--quiet", "origin", "main"])
    wt = Path(tempfile.mkdtemp(prefix="release-meta-"))
    run(["git", "-C", str(root), "worktree", "add", "--quiet", "-B", branch, str(wt), "origin/main"])
    try:
        run(["git", "-C", str(wt), "update-index", "--cacheinfo", f"160000,{sha},{r['sub']}"])
        what = "CLI" if name == "app" else "firmware"
        title = f"chore: point the {r['sub']} gitlink at {what} {version}"
        run(["git", "-C", str(wt), "commit", "--quiet", "-m", title])
        run(["git", "-C", str(wt), "push", "--quiet", "-u", "origin", branch])
        body = (f"The {what} {version} is released: https://github.com/{r['gh']}/releases/tag/{version}\n\n"
                f"The `{r['sub']}` gitlink moves to `{sha[:7]}`, the commit of tag `{version}`.\n")
        body += "\nThis PR publishes nothing. Never publish a GitHub Release from this repository."
        url = run(["gh", "pr", "create", "-R", META_GH, "--base", "main", "--head", branch,
                   "--title", title, "--body", body], cwd=wt)
        print(f"  ok   meta PR {url}")
    finally:
        run(["git", "-C", str(root), "worktree", "remove", "--force", str(wt)], check=False)
        run(["git", "-C", str(root), "branch", "-D", branch], check=False)


def publish(name, version, sha, stable, root, no_meta):
    r = REPOS[name]
    path = root / r["sub"]
    run(["git", "-C", str(path), "tag", "-a", version, "-m", version, sha])
    run(["git", "-C", str(path), "push", "--quiet", "origin", f"refs/tags/{version}"])
    print(f"  ok   pushed tag {version} -> {sha[:7]}  (PUBLISHED: from here on {version} is spent)")

    result = watch(r, version)
    if result is False:
        print("\nThe release run failed. Recovery (RELEASING.md 2.3):")
        if r["pypi"]:
            print(f"  - If PyPI has {version}: do not use {version} again; fix the cause and release the next number.")
            print("  - If GitHub has the release but PyPI does not: run 'Publish to PyPI.org' by hand with the tag.")
        print(f"  - If the run failed before the release was created: "
              f"git -C {path} push origin :refs/tags/{version} && git -C {path} tag -d {version}; "
              "fix the cause, then release again.")
        return 1
    if not verify(r, version, stable):
        return 1
    if stable and not no_meta:
        meta_followup(name, version, sha, root)
    print(f"\nDONE {r['sub']} {version}")
    return 0


# --- self-test ----------------------------------------------------------------

def selftest():
    cases = [
        ("3.2.7b3", "pre", "3.2.7b4"), ("3.2.6", "pre", "3.2.7b1"), ("3.3.0rc1", "pre", "3.3.0rc2"),
        ("3.2.7b3", "regular", "3.2.7"), ("3.2.6", "regular", "3.2.7"), ("3.3.0rc2", "regular", "3.3.0"),
        ("3.2.7b3", "minor", "3.3.0b1"), ("3.2.6", "minor", "3.3.0b1"),
        ("3.2.7b3", "major", "4.0.0b1"), ("3.9.9", "major", "4.0.0b1"),
    ]
    for latest, kind, want in cases:
        got = next_version(latest, kind)
        assert got == want, (latest, kind, got, want)
        assert sort_key(got) > sort_key(latest), (latest, got)
    assert frame_floor('#define CF_VERSION 1\n#define CF_MIN_FEATURE "3.3"\n') == (3, 3)
    assert frame_floor("VERSION = 1\nMIN_FEATURE = (3, 3)\n") == (3, 3)
    assert frame_floor("") is None and frame_floor(None) is None
    assert frame_floor("VERSION = 1\nMIN_FEATURE = (3, 3)  # floor\n") is None
    assert parse("3.2.3b3")[:2] < (3, 3) and not parse("3.3.0b1")[:2] < (3, 3)
    order = ["3.1.0b8", "3.1.0rc1", "3.1.0", "3.1.1b1", "3.1.10", "3.10.0b1"]
    assert sorted(["3.1.10", "3.1.0", "3.10.0b1", "3.1.0rc1", "3.1.1b1", "3.1.0b8"], key=sort_key) == order
    assert parse("v1.42") is None and parse("archive/x") is None
    tags = {"3.3.4b1": "a", "3.3.4": "a", "3.3.5b1": "b", "3.3.5rc1": "b"}
    assert promotable_betas(tags, "a", "3.3.5") == []
    assert promotable_betas(tags, "a", "3.3.4") == ["3.3.4b1"]
    assert sorted(promotable_betas(tags, "b", "3.3.5")) == ["3.3.5b1", "3.3.5rc1"]
    a, b = "a" * 40, "b" * 40
    assert gitlink_decision(a, a, True) == "same"
    assert gitlink_decision(b, a, True) == "later"
    assert gitlink_decision(b, a, False) == "move"
    assert gitlink_decision(None, a, False) == "move"

    print(f"selftest ok ({len(cases)} version cases)")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo", nargs="?", choices=REPOS)
    ap.add_argument("type", nargs="?", choices=TYPES)
    ap.add_argument("--yes", action="store_true", help="push the tag and publish")
    ap.add_argument("--expect", metavar="VERSION", help="with --yes: the version the operator confirmed")
    ap.add_argument("--no-meta", action="store_true", help="skip the meta gitlink PR")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.repo and a.type):
        ap.error("repo and type are required")
    if a.yes and not a.expect:
        ap.error("--yes needs --expect <VERSION> from the dry run")

    root = meta_root()
    version, sha, stable, fails = plan(a.repo, a.type, root)
    if fails:
        print(f"\nREFUSED {a.repo} {version}: {fails} check(s) failed. Nothing pushed.")
        return 1
    if not a.yes:
        kind = "stable" if stable else "pre-release"
        print(f"\nPLAN {a.repo} {version} ({kind}) on origin/main {sha[:7]}")
        print(f"  publish: python3 {Path(__file__).resolve()} {a.repo} {a.type} --yes --expect {version}")
        return 0
    if a.expect != version:
        print(f"\nREFUSED: the next version is now {version}, not the confirmed {a.expect}. Nothing pushed.")
        return 1
    return publish(a.repo, version, sha, stable, root, a.no_meta)


if __name__ == "__main__":
    sys.exit(main())
