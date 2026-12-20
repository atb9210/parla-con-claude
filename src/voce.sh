#!/bin/bash
# Avvia (o riattacca) la sessione vocale: tmux "claude" con Claude Code nella finestra 0 e l'ascolto nella finestra 1.
S=claude
if ! tmux has-session -t $S 2>/dev/null; then
  tmux new-session -d -s $S -n claude -c ~ "claude"
  tmux new-window -t $S -n ascolto -c ~ "${PYTHON:-python3} ${PARLA_DIR:-$HOME/parla-con-claude}/src/ascolta.py $S:claude.0; read"
  tmux select-window -t $S:claude
fi
exec tmux attach -t $S
