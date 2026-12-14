<p align="left"><img src="https://raw.githubusercontent.com/henols/firestarter/main/images/branding/firestarter_logo_horizontal.png" alt="Firestarter EPROM Programmer" width="400"></p>

# Releasing Firestarter

This runbook tells the maintainer how to make a release. It is written for the operator, and for a
person who must make a release when the operator is not available.

`firestarter_app` and `firestarter_fw` release independently. Each has its own version numbers,
its own schedule and its own release workflow. No release in one repository needs a release in
the other.

---

## 1. What publishes

Each sub-repository has one working branch, `main`. All work goes to `main` through pull requests.

| Event | What occurs |
|---|---|
| A merge or a push to `main` | CI only. Nothing publishes. |
| A push of a tag `X.Y.ZbN` or `X.Y.ZrcN` | A pre-release. The app: a GitHub pre-release and a PyPI pre-release. The firmware: a GitHub pre-release with dev tools in each `.hex`, including the `micropetal` image. |
| A push of a tag `X.Y.Z` | A stable release, marked "Latest" only when it is the highest stable version. The app: also a PyPI release. The firmware: `.hex` files without dev tools. |
| A push or a tag in the meta repository | Nothing. |

`firestarter_ui` publishes in the same way from its own `release.yml`. Its
[DEVELOPMENT.md](https://github.com/henols/firestarter_ui/blob/main/DEVELOPMENT.md) has the steps.

**The tag is the version.** No file in a sub-repository holds the version, and no bot commits a
version change.

- App: `setuptools-scm` reads the tag when it builds the package.
- Firmware: `version_from_git.py` reads the tag when PlatformIO builds the image. The workflow also
  writes the tag into `include/version.h` for the CMake build of the PY32F071 port (`micropetal`).

Between two tags, a build gets a development version, in the form `X.Y.ZbN.devM`. This is a PEP 440
pre-release, so a development build behaves as a beta build.

The release workflow (`.github/workflows/release.yml`) refuses a tag in these cases:

- The tag does not have the shape `X.Y.Z`, `X.Y.ZbN` or `X.Y.ZrcN`.
- The tag points at a commit that is not on `main`.

**A PyPI version can never be used again.** A failed app release that reached PyPI needs a new
version number. A test release is acceptable: use a spare `bN` number.

---

## 2. Make a release

The release script is in the meta repository. Run it from the meta checkout, with both
sub-repositories checked out, and with `gh` logged in. In Claude Code, the `release` skill runs
it.

```bash
S=.claude/skills/release/scripts
python3 $S/release.py <app|fw> <pre|regular|minor|major>          # dry run: checks + PLAN
python3 $S/release.py <app|fw> <type> --yes --expect <VERSION>    # publish
```

| Type | From a beta `X.Y.ZbN` | From a stable `X.Y.Z` |
|---|---|---|
| `pre` | `X.Y.Zb(N+1)` | `X.Y.(Z+1)b1` |
| `regular` (stable) | `X.Y.Z` | refused: a stable release needs a beta of the same commit |
| `minor` | `X.(Y+1).0b1` | `X.(Y+1).0b1` |
| `major` | `(X+1).0.0b1` | `(X+1).0.0b1` |

1. Merge the pull requests for the release to `main`.
2. Run the dry run. The script computes the version from the tags on origin. It checks that the
   tag is free and sorts above every release tag, that CI on the commit is green, and that the
   version is not below the binary-frame floor. For a stable release, it also checks section 2.1.
3. Read the `PLAN`. To publish, run the `publish:` line that it prints. The script pushes the tag
   on `origin/main`, follows the release run, and checks the GitHub release and PyPI. After a
   stable release, it opens a meta pull request that records the CHANGELOG entry and moves the
   gitlink.

Without the meta checkout, you can push the tag yourself. `release.yml` still checks the tag:

```bash
git fetch origin
git tag -a <X.Y.ZbN> -m <X.Y.ZbN> origin/main
git push origin <X.Y.ZbN>
```

### 2.1 Before a stable release

- [ ] The release entry in the meta [`CHANGELOG.md`](CHANGELOG.md) is written.
- [ ] The wiki page [Install](https://github.com/henols/firestarter/wiki/Install) agrees with the
      release, and the [open issues](https://github.com/henols/firestarter/issues) hold no
      blocker.
- [ ] A pre-release of the same commit is green and was tested.

### 2.2 After a release

- App: in a clean virtual environment, run `pip install firestarter==<version>` (add `--pre` for a
  pre-release). Then run `firestarter --version`.
- Firmware: on a real board, run `firestarter fw -i -b <board>`, then `firestarter fw`. The two
  versions agree.

### 2.3 If a release fails

- The run failed before the release was created: delete the tag, fix the cause on `main`, and tag
  again. To delete the tag, run `git push origin :refs/tags/<version>` and `git tag -d <version>`.
- The app reached GitHub but not PyPI: run the `Publish to PyPI.org` workflow by hand, with the
  tag as input.
- The app reached PyPI: do not use the version again. Fix the cause and release the next number.

---

## 3. Version numbers

PEP 440 sets the order: `X.Y.ZbN` < `X.Y.Z` < `X.Y.(Z+1)b1` < `X.Y.(Z+1)`.

- A pre-release of the next version starts after the last stable release. After a stable `X.Y.Z`,
  the next pre-release is `X.Y.(Z+1)b1` or `X.(Y+1).0b1`, never `X.Y.Zb(N+1)`. `pip` and
  `firestarter fw` sort that below `X.Y.Z`, so they never offer it. The release script never gives
  such a version.
- A firmware change that breaks the wire protocol increases `X.Y`. The CLI refuses firmware whose
  `X.Y` is higher than its own. This check is the only coupling between the two
  repositories. It operates at run time, not at release time.

---

## 4. Users of an older CLI

A 2.0.x CLI asks for the newest stable firmware at
`https://api.github.com/repos/henols/firestarter_fw/releases/latest`. It offers that firmware even
when it is a newer major version. After a 2.0.x CLI installs 3.x firmware, it cannot connect to
the board. No chip is damaged. The user must upgrade the CLI.

The protection for older CLIs is the documentation:

- The wiki page [Install](https://github.com/henols/firestarter/wiki/Install) and the
  [`CHANGELOG.md`](CHANGELOG.md) say "upgrade the CLI first".
- The first line of the firmware release notes says the same.

---

## 5. The meta repository

The meta repository publishes nothing. To mark a milestone:

1. Open a pull request that moves the gitlinks to the commits that you want to record. Merge it.
2. Push a bare tag only: `git tag v<milestone> && git push origin v<milestone>`.

**Never publish a GitHub Release from the meta repository.** A milestone tag `vN.M` parses as the
PEP 440 version `N.M`, which is lower than the current firmware versions. A CLI that reads firmware
releases from the meta repository would then report "firmware up to date" for all time.
