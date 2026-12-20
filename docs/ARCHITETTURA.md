# Architettura

## Flusso
Lettura e ascolto sono separati: la lettura (hook `Stop`) non usa tmux; tmux serve solo all'ascolto, per scrivere nel prompt e per vedere se c'è un menu aperto.

```
voce.sh ─ tmux "claude" ─ finestra 0: Claude Code
                        └ finestra 1: ascolta.py
ascolta.py: microfono → soglia sul volume → WAV → Whisper → tmux send-keys
hook Stop:  leggi-risposta.sh → leggi-risposta-play.sh → Piper → afplay
```

## Moduli
| File | Compito |
|---|---|
| `src/voce.sh` | Crea (o riattacca) la sessione tmux con Claude e l'ascolto. |
| `src/ascolta.py` | Rilevamento voce, trascrizione, filtri, invio nel pane. |
| `src/avvia-piper.sh` | Accende il server Piper locale (porta 5005) se spento. |
| `src/hook/leggi-risposta.sh` | Hook `Stop`: prende l'ultima risposta, toglie markdown, la passa al lettore. |
| `src/hook/leggi-risposta-play.sh` | Divide in frasi, sintetizza in ordine, riproduce. |

## Scelte e perché
- **Soglia sul volume, non VAD.** Poche righe, nessuna dipendenza. Soglia = rumore di fondo × 3, con minimo fisso. Alternativa: Silero VAD, più precisa, più pesante. Non provata.
- **Mezzo duplex.** Il microfono sente Claude: mentre `afplay` o il lettore sono attivi, e per 0,6 s dopo, l'audio è scartato.
- **tmux send-keys (solo ascolto).** Funziona con qualunque terminale e non serve Hammerspoon; permette anche di leggere il pane per capire se c'è un menu aperto.
- **Piper con ripiego su Kokoro.** Piper è la voce scelta; se il server non risponde, Kokoro (porta 8880) copre.
- **Sintesi in ordine, una frase alla volta.** Il commento nel codice dice che in parallelo si rallentano a vicenda; la prima frase parte appena pronta. Non l'abbiamo cronometrato.
- **Server HTTP separati** (Whisper, Piper, Kokoro): si cambiano senza toccare il resto.
