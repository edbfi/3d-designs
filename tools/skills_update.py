# SPDX-License-Identifier: AGPL-3.0-or-later
"""Review a text-to-cad release before updating Codex and Claude's marketplace pin."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

SOURCE = "earthtojake/text-to-cad"
NAMES = ("cad", "engineering-drawing")
LOCK = Path("skills-lock.json")
SETTINGS = Path(".claude/settings.json")
SKILLS = Path(".agents/skills")
TARGETS = (LOCK, SETTINGS, *(SKILLS / name for name in NAMES))
CLI = ("bunx", "--bun", "skills@1.10.1")


def output(*args, cwd="."):
    return subprocess.check_output(args, cwd=cwd, text=True)


def version(tag):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError(f"Expected a stable text-to-cad release, got {tag!r}")
    return tuple(map(int, tag[1:].split(".")))


def pins(lock):
    entries = lock["skills"]
    if lock["version"] != 2 or set(entries) != set(NAMES):
        raise ValueError("Expected a v2 lock with only cad and engineering-drawing")
    tag, commit = entries["cad"]["ref"], entries["cad"]["commit"]
    version(tag)
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError(f"Invalid commit for {tag}")
    for name, entry in entries.items():
        expected = {
            "source": SOURCE, "sourceType": "github", "skillPath": f"skills/{name}/SKILL.md",
            "ref": tag, "commit": commit, "computedHash": entry["computedHash"],
        }
        if entry != expected or not re.fullmatch("[0-9a-f]{64}", entry["computedHash"]):
            raise ValueError(f"Invalid or inconsistent text-to-cad pin for {name}")
    return tag, commit


def marketplace(settings):
    return settings["extraKnownMarketplaces"]["earthtojake"]["source"]


def validate(lock, settings):
    tag, commit = pins(lock)
    source = marketplace(settings)
    if source["source"] != "github" or source["repo"] != SOURCE or source["ref"] != tag:
        raise ValueError(f"Claude's {SOURCE} marketplace must also use {tag}")
    for path in TARGETS[2:]:
        rule = output("git", "-c", "core.excludesFile=/dev/null", "check-ignore",
                      "--no-index", "-v", path / "SKILL.md")
        if not rule.startswith(".gitignore:") or f":/{path}/\t" not in rule:
            raise ValueError(f"Expected /{path}/ in .gitignore")
    if output("git", "ls-files", "--", *TARGETS[2:]):
        raise ValueError("Generated Codex skills must stay out of Git")
    return tag, commit


def latest(current, commit):
    release = json.loads(output("curl", "-fsSL", "--max-time", "30",
                                f"https://api.github.com/repos/{SOURCE}/releases/latest"))
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or version(tag) < version(current):
        raise ValueError(f"Refusing unstable release or downgrade to {tag!r}")
    refs = output("git", "ls-remote", "--tags", f"https://github.com/{SOURCE}.git",
                  f"refs/tags/{current}", f"refs/tags/{current}^{{}}",
                  f"refs/tags/{tag}", f"refs/tags/{tag}^{{}}")
    tags = {ref: sha for sha, ref in map(str.split, refs.splitlines())}

    def resolve(name):
        ref = f"refs/tags/{name}"
        if ref not in tags:
            raise ValueError(f"Upstream tag {name} not found in {SOURCE}")
        return tags.get(ref + "^{}", tags[ref])

    if resolve(current) != commit:
        raise ValueError(f"Upstream tag {current} moved since it was locked")
    return tag, resolve(tag)


def snapshot(path):
    """Include all file and directory permissions without following links."""
    if path.is_symlink():
        raise ValueError(f"Unexpected symlink at {path}")
    mode = stat.S_IMODE(path.stat().st_mode)
    if path.is_dir():
        return mode, {p.name: snapshot(p) for p in path.iterdir()}
    if not path.is_file():
        raise ValueError(f"Expected a regular file at {path}")
    return mode, path.read_bytes()


def clean_targets():
    for path in (LOCK, SETTINGS.parent, SETTINGS, SKILLS.parent, SKILLS):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink at {path}")
    if output("git", "status", "--porcelain", "--", LOCK, SETTINGS):
        raise ValueError(f"Commit or set aside edits to {LOCK} and {SETTINGS} first")


def clean(old):
    clean_targets()
    for path in TARGETS:
        if path in (LOCK, SETTINGS) or path.exists() or path.is_symlink():
            if snapshot(path) != snapshot(old / path):
                raise ValueError(f"Local changes to {path}. Inspect them before updating.")


def installed(root):
    """Only Codex skills may be created in these empty staging directories."""
    if set(root.iterdir()) != {root / LOCK, root / ".agents"}:
        raise ValueError("Unexpected files or agent installs alongside Codex")
    if (root / ".agents").is_symlink() or set((root / ".agents").iterdir()) != {root / SKILLS}:
        raise ValueError("Unexpected agent layout")
    tree = snapshot(root / SKILLS)
    if {p.name for p in (root / SKILLS).iterdir()} != set(NAMES):
        raise ValueError("Incomplete or unexpected Codex skill selection")
    for name in NAMES:
        if not (root / SKILLS / name / "SKILL.md").is_file():
            raise ValueError(f"Missing restored {name}/SKILL.md")
    return tree


def restore(root):
    original = (root / LOCK).read_bytes()
    output(*CLI, "install", "--agent", "codex", "--frozen-lockfile", cwd=root)
    if (root / LOCK).read_bytes() != original:
        raise ValueError("Frozen restore changed the lock")
    return installed(root)


def apply(old, new):
    # Rename on the checkout filesystem. Keep the backups if rollback itself fails.
    work = Path(tempfile.mkdtemp(dir=".", prefix=".skills-update-"))
    staged, backup = work / "staged", work / "backup"
    started = []
    try:
        shutil.copytree(new, staged)
        clean(old)
        SKILLS.mkdir(parents=True, exist_ok=True)
        for path in TARGETS:
            saved = backup / path
            saved.parent.mkdir(parents=True, exist_ok=True)
            # A signal may arrive immediately after either rename.
            started.append(path)
            if path.exists():
                path.rename(saved)
            (staged / path).rename(path)
        for path in TARGETS:
            if snapshot(path) != snapshot(new / path):
                raise ValueError(f"Failed to verify {path}")
    except BaseException:
        for path in reversed(started):
            if not (staged / path).exists():
                path.rename(staged / path)
            if (backup / path).exists():
                (backup / path).rename(path)
        shutil.rmtree(work)
        raise
    shutil.rmtree(work)


def update(temp, check):
    clean_targets()
    old, new, proposal = (temp / name for name in ("old", "new", "proposal"))
    for root in (old, new, proposal):
        root.mkdir()
    shutil.copy2(LOCK, old / LOCK)
    settings_mode, source = snapshot(SETTINGS)
    lock = json.loads((old / LOCK).read_bytes())
    settings = json.loads(source)
    current, commit = validate(lock, settings)
    tag, target = latest(current, commit)
    if current == tag:
        print(f"cad and engineering-drawing are current at {tag}")
        return 0

    print(f"cad and engineering-drawing {current} -> {tag}\n"
          f"https://github.com/{SOURCE}/compare/{current}...{tag}", flush=True)
    output(*CLI, "add", f"{SOURCE}#{tag}", "-s", *NAMES, "-a", "codex",
           "-y", "--json", cwd=proposal)
    candidate = json.loads((proposal / LOCK).read_bytes())
    if pins(candidate) != (tag, target):
        raise ValueError("Proposed skills do not match the published release")
    for name in NAMES:
        for key in ("ref", "commit", "computedHash"):
            lock["skills"][name][key] = candidate["skills"][name][key]
    marketplace(settings)["ref"] = tag
    validate(lock, settings)
    (new / LOCK).write_text(json.dumps(lock, indent=2) + "\n")
    proposed = installed(proposal)
    restore(old)
    if restore(new) != proposed:
        raise ValueError("Proposed skills differ from the frozen restore")

    (old / SETTINGS).parent.mkdir()
    (old / SETTINGS).write_bytes(source)
    (old / SETTINGS).chmod(settings_mode)
    (new / SETTINGS).parent.mkdir()
    # Restrict the change to the marketplace ref, even with custom Claude settings.
    updated = source.replace(json.dumps(current).encode(), json.dumps(tag).encode())
    if json.loads(updated) != settings:
        raise ValueError(f"Cannot change only the marketplace ref in {SETTINGS}")
    (new / SETTINGS).write_bytes(updated)

    for path in (LOCK, SETTINGS):
        shutil.copymode(old / path, new / path)
    clean(old)
    diff = subprocess.run(["git", "--no-pager", "diff", "--no-index", "--no-ext-diff",
                           "--no-textconv", "old", "new"], cwd=temp)
    if diff.returncode != 1:
        raise ValueError("Could not display the proposed update")
    print("Refresh the Claude plugin separately and check the CAD CLI with cad doctor --check.")
    if check or not sys.stdin.isatty() or not sys.stdout.isatty():
        return 1
    try:
        answer = input("Apply this release? [y/N] ")
    except EOFError:
        print("Update cancelled.")
        return 0
    if answer.strip().lower() in ("y", "yes"):
        apply(old, new)
        print(f"Updated to {tag}. Review and commit {LOCK} and {SETTINGS} together.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--validate", action="store_true", help="check the project pins offline")
    mode.add_argument("--check", action="store_true", help="preview only, exit 1 if newer")
    args = parser.parse_args()
    if args.validate:
        validate(json.loads(LOCK.read_bytes()), json.loads(SETTINGS.read_bytes()))
        return 0

    with tempfile.TemporaryDirectory() as temp:
        for key in output("git", "rev-parse", "--local-env-vars").splitlines():
            os.environ.pop(key, None)
        os.environ.pop("GH_HOST", None)
        os.environ.update(DO_NOT_TRACK="1", XDG_STATE_HOME=str(Path(temp) / "state"))
        return update(Path(temp), args.check)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, subprocess.CalledProcessError) as error:
        print(f"skills-update: {error}", file=sys.stderr)
        sys.exit(2)
