FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y bash coreutils python3 python3-pytest tmux && rm -rf /var/lib/apt/lists/*

COPY examples.md /app/examples.md

WORKDIR /app