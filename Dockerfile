# syntax=docker/dockerfile:1

FROM ghcr.io/prefix-dev/pixi:latest

WORKDIR /app

# Copy env spec first for better layer caching
COPY pixi.toml pyproject.toml .pre-commit-config.yaml ./
RUN pixi install

# Copy the rest
COPY . .

CMD ["pixi", "run", "build"]

