# syntax=docker/dockerfile:1

FROM ghcr.io/prefix-dev/pixi:latest

WORKDIR /app

COPY pixi.toml pyproject.toml .pre-commit-config.yaml ./
RUN pixi install

COPY . .

CMD ["pixi", "run", "build"]
