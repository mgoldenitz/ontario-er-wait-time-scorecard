#!/usr/bin/env bash
# Runs the analysis from the repository folder. Use Git Bash on Windows.
# Before you run it: install requirements.txt and put the Ontario Health files in data/ (see data/README.md).
# Set PYTHON to choose a Python, for example: PYTHON=py ./run_all.sh
set -euo pipefail
cd "$(dirname "$0")"
"${PYTHON:-python}" er_analysis.py
