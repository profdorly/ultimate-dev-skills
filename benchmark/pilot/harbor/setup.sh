#!/bin/bash
set -euo pipefail
pilot_dir="$(cd "$(dirname "$0")/.." && pwd)"
uv venv --python 3.12 "$pilot_dir/.runtime"
uv pip install --python "$pilot_dir/.runtime/bin/python" -r "$pilot_dir/harbor/requirements.lock"
docker build -t ultimate-skills-pilot:codex-0.166.0 -f "$pilot_dir/harbor/Dockerfile" "$pilot_dir/harbor"
docker build -t ultimate-skills-gateway:httpx-0.28.1 -f "$pilot_dir/harbor/Gateway.Dockerfile" "$pilot_dir/harbor"
"$pilot_dir/.runtime/bin/python" "$pilot_dir/harbor/build_tasks.py"
"$pilot_dir/.runtime/bin/python" "$pilot_dir/harbor/prepare.py"
