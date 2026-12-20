#!/usr/bin/env bash
# write_emls.sh: run write_emls.py in this repo's pipenv, from any folder

here=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
export PIPENV_PIPFILE="$here/Pipfile"

# pipenv itself must be installed
if ! pipenv --version >/dev/null 2>&1; then
    echo "send_emls: pipenv is not installed." >&2
    if [ -t 0 ] && command -v pacman >/dev/null 2>&1; then
        read -r -p "Install it now with 'sudo pacman -S python-pipenv'? [y/N] " ans
        [ "$ans" = "y" ] || [ "$ans" = "Y" ] || exit 1
        sudo pacman -S python-pipenv || exit 1
    else
        echo "Install pipenv (e.g. 'sudo pacman -S python-pipenv') and rerun." >&2
        exit 1
    fi
fi

# First run on this clone: create the virtualenv and install the dependencies
if ! pipenv --venv >/dev/null 2>&1; then
    echo "write_emls: first run, installing dependencies..." >&2
    pipenv sync >&2 || exit 1
fi

exec pipenv run python "$here/write_emls.py" "$@"
