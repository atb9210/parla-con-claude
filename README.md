<p align="center"><img src="assets/logo.png" width="140" alt="Parla con Claude"></p>

<h1 align="center">Parla con Claude</h1>
<p align="center"><b>Parli al microfono, Claude Code ti risponde a voce. Tutto in locale, dentro il terminale.</b></p>

> Stato: **prototipo funzionante, non ancora ottimizzato.** Usato nelle nostre sessioni, mai misurato (latenza ed errori di trascrizione non hanno numeri). Niente schermate: l'interfaccia è audio.

| | |
|---|---|
| **Problema** | Lavorare con Claude Code a voce, senza plugin a pagamento né app che premono tasti al posto tuo. |
| **Soluzione** | Un hook `Stop` legge ogni risposta di Claude con la voce Piper. In più, un ascolto opzionale trascrive il microfono con Whisper e scrive nel pane tmux. |
| **Stato** | Prototipo. Funziona su macOS; da ottimizzare. |
| **Tecnologie** | Python (`sounddevice`, `numpy`), bash, tmux, Whisper (server locale), Piper (voce italiana `it_IT-paola-medium`), Kokoro come ripiego. |

## Come funziona

Due parti **indipendenti**. La lettura funziona da sola, senza tmux.

```
LETTURA (hook Stop, nessun tmux)
Claude Code → hook Stop → leggi-risposta.sh → Piper (HTTP locale) → afplay

ASCOLTO (opzionale, richiede tmux)
microfono → ascolta.py → Whisper (HTTP locale) → tmux send-keys → Claude Code
```

Se per parlare usi già un altro metodo (per esempio la dettatura di Claude Code), ti basta la lettura. Dettagli in [ARCHITETTURA](docs/ARCHITETTURA.md).

## Documenti

- [PRODOTTO](docs/PRODOTTO.md): per chi, cosa fa, cosa resta fuori
- [ARCHITETTURA](docs/ARCHITETTURA.md): flusso, moduli, scelte con il perché
- [MARCHIO](docs/MARCHIO.md): nome, logo, proposte scartate
- [WORKFLOW](docs/WORKFLOW.md): problemi incontrati, cause, correzioni
- [scheda.pdf](docs/scheda.pdf): una pagina per chi non apre il codice

## Prova in locale

### Lettura (Piper + hook), solo macOS
Servono `uv`, `jq`, `curl`. Comandi provati sul venv in uso (Python 3.12, `piper-tts` 1.9.2); l'installazione da zero con questi passi non è stata rieseguita.

```bash
git clone <questa-repo> ~/parla-con-claude && cd ~/parla-con-claude
uv venv --python 3.12 piper/.venv
uv pip install --python piper/.venv/bin/python "piper-tts[http]"
mkdir -p piper/voci
piper/.venv/bin/python -m piper.download_voices --download-dir piper/voci it_IT-paola-medium
src/avvia-piper.sh          # server su 127.0.0.1:5005
```

Poi aggiungi in `~/.claude/settings.json` l'hook (percorso assoluto della tua copia):

```json
"hooks": { "Stop": [ { "hooks": [ { "type": "command",
  "command": "/percorso/parla-con-claude/src/hook/leggi-risposta.sh" } ] } ] }
```

Spegnere la lettura: `touch ~/.parla-con-claude.off` (riaccendi con `rm`).

### Ascolto (opzionale)
Servono anche `tmux`, `claude`, Python 3 con `sounddevice` e `numpy`, e un server Whisper compatibile con l'API OpenAI su `http://127.0.0.1:2022` (o `WHISPER_URL`). Non incluso.

```bash
src/voce.sh                 # tmux: Claude nella finestra 0, ascolto nella 1
```

Variabili: `PARLA_DIR` (default `~/parla-con-claude`), `PYTHON`, `WHISPER_URL`.

> I percorsi sono stati resi configurabili copiando i sorgenti: **questa versione non è stata rieseguita**, controllata solo la sintassi.

## Limiti e da fare

- Rilevamento della voce solo dal volume (soglia sul rumore di fondo): in ambienti rumorosi sbaglia. Alternativa da provare: Silero VAD.
- Mezzo duplex: mentre Claude parla non ti sente, non puoi interromperlo a voce.
- Dipende da un server Whisper già acceso: qui non è incluso.
- Solo macOS (`afplay`, `pgrep`).
- Nessun test automatico, nessuna misura di latenza.
- La lettura taglia a 500 caratteri e toglie codice e markdown.
