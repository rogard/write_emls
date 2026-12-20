#!/usr/bin/env bash
# write_emls.sh: run write_emls.py in this repo's pipenv, from any folder

here=$(cd "$(dirname "$0")" && pwd)
PIPENV_PIPFILE="$here/Pipfile" exec pipenv run python "$here/write_emls.py" "$@"
