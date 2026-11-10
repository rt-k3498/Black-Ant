from python:3.12-slim

#BUILD
workdir /app

run apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates zstd \
    && curl -fsSL https://ollama.com/install.sh | sh \
    && rm -rf /var/lib/apt/lists/*

copy requirements.txt .
run pip install --no-cache-dir -r requirements.txt
run playwright install --with-deps chromium
copy . .

env BASE_URL=http://127.0.0.1:11434 \
    LLM_MODEL=R3_nano_q4 \
    MAX_CONTEXT_LENGTH=32768 \
    MAX_TOOL_RESULT_CHARS=10000

run ollama serve > /tmp/ollama.log 2>&1 & \
    ollama_pid=$!; \
    until ollama list >/dev/null 2>&1; do sleep 1; done; \
    ollama create R3_nano_q4 -f static/models/R3_nano_q4/Modelfile; \
    result=$?; \
    kill "$ollama_pid"; \
    exit "$result"

#RUNTIME

cmd ["python", "-m", "src.main"]

