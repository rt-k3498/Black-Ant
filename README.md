# Black-Ant

## Installation

From the project directory, with your virtual environment activated:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
```

Configure `.env` using `.env.sample` as a reference. Ollama must be installed and the configured model available.

## Start

From inside the codebase (`Black-Ant/`):

```bash
python -m src.main
```

To run the project as a module, run this from the directory containing `Black-Ant/`:

```bash
python -m Black-Ant
```

## Docker

The image includes Python, Playwright Chromium, Ollama, and the models in
`static/models`. At startup it starts Ollama, waits for readiness, registers
`static/models/R3_nano_q4/Modelfile` as `R3_nano_q4`, and starts terminal chat.

```bash
docker build -f dockerfile -t black-ant .
docker run --rm -it --init --env-file .env \
  -e BASE_URL=http://127.0.0.1:11434 \
  -v black-ant-ollama:/root/.ollama black-ant
```

The volume preserves Ollama's model store. Registration runs on each startup
and reuses existing model data. The GGUF files are copied into the image, so
the build context and image are large.

To select another included model, add `-e LLM_MODEL=R3_nano` before `black-ant`.
The default Modelfile path follows the model name; override it with
`-e MODELFILE=/app/static/models/your-model/Modelfile` if needed.
The name in `.env` must match an included model directory unless `MODELFILE`
is explicitly provided.

For NVIDIA GPU access, install the NVIDIA Container Toolkit on the host and
add `--gpus all` to `docker run`.
