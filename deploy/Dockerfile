# syntax=docker/dockerfile:1
# Puente web image. Two stages: dependencies are resolved from uv.lock in the
# first, and only the virtual environment is copied into the runtime image.
# The build context is the repository root (see compose.yml); the files it
# leaves out are listed in Dockerfile.dockerignore.

ARG PYTHON_IMAGE=python:3.12-slim-trixie

FROM ${PYTHON_IMAGE} AS build
# uv comes from PyPI, pinned, rather than from its GHCR image: one registry
# fewer for hosts with restricted outbound access.
RUN pip install --no-cache-dir --root-user-action=ignore uv==0.11.32
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/app/.venv
WORKDIR /src
# Dependencies first, so editing source code does not invalidate this layer.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project
COPY README.md LICENSE ./
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-editable

FROM ${PYTHON_IMAGE} AS runtime
RUN groupadd --system --gid 10001 puente \
 && useradd --system --uid 10001 --gid puente --home-dir /app --no-create-home puente
COPY --from=build --chown=root:root /app/.venv /app/.venv
ENV PATH="/app/.venv/bin:${PATH}" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app
USER puente
EXPOSE 8000
# --no-access-log is not used: the access log is useful for operators, and
# the H3 scrub keeps reporter addresses out of it (see puente/web/privacy.py).
CMD ["uvicorn", "puente.web.app:create_app", "--factory", \
     "--host", "0.0.0.0", "--port", "8000", \
     "--proxy-headers", "--forwarded-allow-ips", "*", \
     "--no-server-header"]
