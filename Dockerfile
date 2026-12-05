# Taskwright pipeline image for judges: Python 3.12, uv, git, Harbor 0.25, Docker CLI.
# Task containers run as siblings on the host's Docker engine (socket mounted); the model is
# served by Ollama on the host. Mount the repo at the same path inside and outside (see README).
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git make ca-certificates \
    && rm -rf /var/lib/apt/lists/*
COPY --from=docker:27-cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker/compose-bin:v2.29.7 /docker-compose /usr/libexec/docker/cli-plugins/docker-compose
COPY --from=docker/buildx-bin:0.17 /buildx /usr/libexec/docker/cli-plugins/docker-buildx
COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /uvx /usr/local/bin/
ENV UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv PATH="/opt/venv/bin:/root/.local/bin:$PATH" \
    OLLAMA_HOST=http://host.docker.internal:11434
RUN uv tool install --python 3.12 "harbor==0.25.*"
# The repo is mounted at runtime (same path as on the host, so sibling containers see it).
ENTRYPOINT ["sh", "-c", "uv sync --frozen --no-dev -q && exec uv run --no-dev taskwright \"$@\"", "taskwright"]
CMD ["doctor"]
