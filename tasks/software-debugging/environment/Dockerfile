FROM python:3.12-slim

WORKDIR /workspace
COPY app/ /workspace/
COPY examples.md /workspace/examples.md
RUN python -m pip install --no-cache-dir pytest==8.3.5
ENV PYTHONPATH=/workspace
CMD ["bash"]
