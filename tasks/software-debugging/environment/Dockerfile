FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONPATH=/app

RUN apt-get update && apt-get install -y bash coreutils python3 python3-pytest tmux && rm -rf /var/lib/apt/lists/*

COPY app/inventory/ /app/inventory/
COPY additional/examples.md /app/examples.md
COPY additional/additional_instructions.md /app/additional_instructions.md

WORKDIR /app