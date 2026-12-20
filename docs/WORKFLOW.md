# Workflow

Fonte: commenti e logica del codice. Non c'è cronologia git né misure. Le cause segnate (dedotta) sono ricostruite dal codice, non da un test.

| Sintomo | Causa | Correzione | Lezione |
|---|---|---|---|
| Claude si risponde da solo | Il microfono registra la voce di Claude | Mezzo duplex: audio scartato mentre parla + 0,6 s di coda | Chi ascolta deve sapere quando parla l'altro |
| Compaiono frasi tipo "Grazie." o "Sottotitoli…" sul silenzio | Whisper inventa testo su rumore e silenzio | Elenco di allucinazioni note da scartare + lunghezza minima | Filtrare l'output del modello, non fidarsi |
| Un permesso ("Do you want…") rischia di ricevere un "sì" detto a caso | La frase va comunque nel pane | Si legge il pane tmux: con menu aperto non si scrive | Meglio perdere una frase che approvare per errore |
| Una frase che inizia con `/` o `!` diventa comando | Il testo trascritto va nel prompt | Tolti `/ ! # ?` iniziali | Il parlato non deve poter lanciare comandi |
| Trascrizioni vuote | Microfono a volume basso (dedotta) | Picco normalizzato a 0,85 prima di Whisper | Normalizzare l'audio in ingresso |
| Lettura lenta a inizio risposta | Sintesi di tutto il testo prima di suonare (dedotta) | Frase per frase, la prima parte subito | Far partire l'audio appena c'è qualcosa |
| Lettura che si accavalla | Due risposte ravvicinate (dedotta) | Il lettore uccide il precedente (`pid` e `afplay`) prima di partire | Una sola voce alla volta |
