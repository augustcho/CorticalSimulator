#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec "${NUMPY_PYTHON:-python3}" reproduce.py
