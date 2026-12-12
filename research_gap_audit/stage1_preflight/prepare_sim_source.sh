#!/usr/bin/env bash
# Stage the audited evaluator source without modifying a checkout or the simulator image.
set -euo pipefail
[[ $# == 1 ]] || { echo "Usage: $0 NEW_SOURCE_DIR" >&2; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$here" rev-parse --show-toplevel)
source=$1
mkdir "$source"
git -C "$repo" archive f93a3459e OmniGibson/omnigibson | tar -x -C "$source"
git -C "$repo" rev-parse f93a3459e > "$source/commit.txt"
printf '%s\n' "$(realpath "$source/OmniGibson/omnigibson")"
