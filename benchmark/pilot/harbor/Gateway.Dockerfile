FROM ultimate-skills-pilot:codex-0.166.0
USER root
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv && rm -rf /var/lib/apt/lists/* && python3 -m venv /opt/gateway && /opt/gateway/bin/pip install --no-cache-dir httpx==0.28.1
