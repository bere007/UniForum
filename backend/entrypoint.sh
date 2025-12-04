#!/usr/bin/env bash
set -e

python - <<'PY'
import os, pathlib
root = pathlib.Path('.')
if not (root / "manage.py").exists():
    os.system("django-admin startproject uniforum .")
    os.system("python manage.py startapp core")
PY

exec "$@"
