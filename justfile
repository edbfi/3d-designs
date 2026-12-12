# SPDX-License-Identifier: AGPL-3.0-or-later
set shell := ["bash", "-euo", "pipefail", "-c"]

# List the recipes
default:
    @just --list

# Install the repository's Git hooks
hooks-install:
    prek install

# Run all manual prek checks
check:
    prek run --all-files --hook-stage manual

# Restore the locked Codex skills
skills-install:
    DO_NOT_TRACK=1 bunx --bun skills@1.10.1 install --agent codex --frozen-lockfile

# Preview with --check or review and apply the latest stable text-to-cad release
[no-exit-message]
[positional-arguments]
skills-update *args:
    @python3 tools/skills_update.py "$@"

# Build one design in Docker with an optional --only filter
[positional-arguments]
build design only="":
    #!/usr/bin/env bash
    set -euo pipefail
    if [[ -z $1 || $1 == .* || $1 == */* || -L $1 || ! -f $1/tools/build.py ]]; then
        echo "Expected a top-level design folder, got '$1'" >&2
        exit 2
    fi
    cd "./$1"
    args=(python3 tools/build.py --jobs 2)
    if [[ -n $2 ]]; then
        args+=("--only=$2")
    fi
    exec ../tools/docker/run.sh "${args[@]}"
