<p align="center"><img src="assets/logo.png" width="140" alt="Parla con Claude"></p>

<h1 align="center">Parla con Claude</h1>
<p align="center"><b>Parli al microfono, Claude Code ti risponde a voce. Tutto in locale, dentro il terminale.</b></p>

> Stato: **prototipo funzionante, non ancora ottimizzato.** Usato nelle nostre sessioni, mai misurato (latenza ed errori di trascrizione non hanno numeri). Niente schermate: l'interfaccia è audio.

| | |
|---|---|
| **Problema** | Lavorare con Claude Code a voce, senza plugin a pagamento né app che premono tasti al posto tuo. |
| **Soluzione** | Uno script ascolta il microfono, trascrive con Whisper locale e scrive nel pane tmux di Claude. Un hook `Stop` legge la risposta con la voce Piper. |
| **Stato** | Prototipo. Funziona su macOS; da ottimizzare. |
| **Tecnologie** | Python (`sounddevice`, `numpy`), bash, tmux, Whisper (server locale), Piper (voce italiana `it_IT-paola-medium`), Kokoro come ripiego. |

## Come funziona

```
microfono → ascolta.py → Whisper (HTTP locale) → tmux send-keys → Claude Code
Claude Code → hook Stop → leggi-risposta.sh → Piper (HTTP locale) → afplay
```

`ascolta.py` rileva la voce dal volume, ignora il microfono mentre Claude parla e non scrive se Claude aspetta una conferma. Dettagli in [ARCHITETTURA](docs/ARCHITETTURA.md).

## Documenti

- [PRODOTTO](docs/PRODOTTO.md): per chi, cosa fa, cosa resta fuori
- [ARCHITETTURA](docs/ARCHITETTURA.md): flusso, moduli, scelte con il perché
- [WORKFLOW](docs/WORKFLOW.md): problemi incontrati, cause, correzioni
- [scheda.pdf](docs/scheda.pdf): una pagina per chi non apre il codice

## Prova in locale

Servono macOS, `tmux`, `claude`, Python 3 con `sounddevice` e `numpy`, un server Whisper compatibile con l'API OpenAI su `http://127.0.0.1:2022` (o `WHISPER_URL`) e Piper.

```bash
git clone <questa-repo> ~/parla-con-claude && cd ~/parla-con-claude
# 1. Piper in ./piper (venv con piper-tts + voce it_IT-paola-medium in piper/voci/)
# 2. Hook Stop in ~/.claude/settings.json che esegue src/hook/leggi-risposta.sh
# 3. Avvio
src/voce.sh
```

Variabili: `PARLA_DIR` (default `~/parla-con-claude`), `PYTHON`, `WHISPER_URL`. Spegnere la lettura: `touch ~/.parla-con-claude.off`.

> I percorsi sono stati resi configurabili copiando i sorgenti: **questa versione non è stata rieseguita**, controllata solo la sintassi.

## Limiti e da fare

- Rilevamento della voce solo dal volume (soglia sul rumore di fondo): in ambienti rumorosi sbaglia. Alternativa da provare: Silero VAD.
- Mezzo duplex: mentre Claude parla non ti sente, non puoi interromperlo a voce.
- Dipende da un server Whisper già acceso: qui non è incluso.
- Solo macOS (`afplay`, `pgrep`).
- Nessun test automatico, nessuna misura di latenza.
- La lettura taglia a 500 caratteri e toglie codice e markdown.
