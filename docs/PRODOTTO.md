# Prodotto

**Per chi:** chi usa Claude Code da terminale e vuole parlargli invece di scrivere.

**Cosa fa** (due parti, usabili separatamente)
- Ascolta il microfono e scrive la frase trascritta nella sessione Claude (tmux).
- Legge ad alta voce l'ultima risposta di Claude, frase per frase.
- Non risponde mai "sì" a un permesso per sbaglio: con un menu aperto non scrive.

**Principi**
1. Tutto in locale: niente audio verso servizi esterni.
2. Meglio perdere una frase che dare un comando sbagliato.
3. Pochi pezzi, tutti sostituibili (Whisper, Piper, Kokoro parlano via HTTP).

**Fuori dal progetto (per ora)**
- Interrompere Claude a voce.
- Parola di attivazione.
- Windows e Linux.
- Qualsiasi misura di qualità: non è stata fatta.
