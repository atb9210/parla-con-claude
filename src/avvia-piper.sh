#!/bin/bash
# Accende il server Piper (voce italiana Paola, ~1.1x, più espressiva) se non è già acceso. Porta 5005, solo locale.
curl -s -m 1 localhost:5005/health >/dev/null && exit 0
cd "${PARLA_DIR:-$HOME/parla-con-claude}/piper" && nohup .venv/bin/python -m piper.http_server --host 127.0.0.1 --port 5005 \
  -m voci/it_IT-paola-medium.onnx --length-scale 0.92 --noise-scale 0.8 --noise-w-scale 0.95 > server.log 2>&1 &
for _ in $(seq 1 50); do curl -s -m 1 localhost:5005/health >/dev/null && exit 0; sleep 0.1; done
