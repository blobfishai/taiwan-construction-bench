#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
echo "==> Building offline Harbor 1.0 base image (tcb-python:3.12)..."
docker build -t tcb-python:3.12 -f docker/Dockerfile.base .
echo "==> Running offline verification (verify.py + pytest)..."
python3 verify.py
pytest -q
echo "==> Ready! Run a Harbor oracle check with: harbor run -p tasks/XD-14-01 -a oracle"
