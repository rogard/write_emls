#!/usr/bin/env bash
# write_emls.sh: run write_emls.py in this repo's pipenv, from any folder

here=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
export PIPENV_PIPFILE="$here/Pipfile"

# First run on this clone: create the virtualenv and install the dependencies
if ! pipenv --venv >/dev/null 2>&1; then
    echo "write_emls: first run, installing dependencies..." >&2
    pipenv sync >&2 || exit 1
fi

exec pipenv run python "$here/write_emls.py" "$@"
