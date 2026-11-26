FROM node:22-bookworm-slim@sha256:4b150b48b4116e2a22f2c39cc27025fbf4f153e2078fd3b14d159fdb5c7279da
RUN apt-get update && apt-get install -y --no-install-recommends python3 git curl ca-certificates ripgrep procps \
    && rm -rf /var/lib/apt/lists/* \
    && npm install -g @openai/codex@0.166.0 \
    && codex --version
RUN useradd --create-home --uid 1001 agent && mkdir /app /home/agent/.codex && chown agent:agent /app /home/agent/.codex
ENV HOME=/home/agent CODEX_HOME=/home/agent/.codex
WORKDIR /app
USER agent
