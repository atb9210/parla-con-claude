#!/usr/bin/env python3
"""Ascolta il microfono, trascrive con Whisper locale e scrive il testo nella sessione Claude dentro tmux.
Uso: ascolta.py [pane-tmux]   (default: claude:0.0)
- Mezzo duplex: mentre Claude parla (lettore attivo) il microfono è ignorato, + 0,6 s di coda.
- Non scrive se Claude sta aspettando una conferma (menu aperto): meglio perdere una frase che rispondere "sì" a un permesso.
- Ctrl+C per fermare."""
import io, os, re, subprocess, sys, time, wave
import numpy as np
import sounddevice as sd

PANE = sys.argv[1] if len(sys.argv) > 1 else "claude:0.0"
RATE, FRAME_MS = 16000, 30
FRAME = RATE * FRAME_MS // 1000
START_FRAMES, END_MS, MIN_MS, MAX_MS, PRE_MS = 3, 1000, 400, 30000, 300
START_RATIO, MIN_START_RMS, TAIL_S = 3.0, 0.007, 0.6
WHISPER = os.environ.get("WHISPER_URL", "http://127.0.0.1:2022/v1/audio/transcriptions")
# frasi che Whisper inventa sul silenzio o sul rumore
ALLUCINAZIONI = re.compile(r"^grazie\W*$|sottotitoli|amara\.org|grazie per la visione|\[musica\]|\(musica\)|^[\W_]*$", re.I)


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))))


def claude_parla():
    return subprocess.run(["pgrep", "-f", "leggi-risposta-play|afplay"], capture_output=True).returncode == 0


def menu_aperto():
    """True se nel pane c'è una domanda/permesso a cui una frase detta a caso risponderebbe."""
    out = subprocess.run(["tmux", "capture-pane", "-p", "-t", PANE], capture_output=True, text=True).stdout
    ultime = "\n".join(out.strip().splitlines()[-14:])
    return bool(re.search(r"Do you want|Would you like|❯ *\d\.|\(esc to cancel\)|Enter to select", ultime))


def trascrivi(audio):
    audio = audio / max(float(np.max(np.abs(audio))), 1e-4) * 0.85   # il microfono è basso: porto il picco a 0,85
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    r = subprocess.run(["curl", "-s", "-m", "60", WHISPER, "-F", "file=@-;filename=a.wav;type=audio/wav",
                        "-F", "model=whisper-1", "-F", "language=it", "-F", "response_format=text"],
                       input=buf.getvalue(), capture_output=True)
    return r.stdout.decode("utf-8", "ignore").strip()


def pulisci(t):
    t = " ".join(t.split())                    # via a capo e spazi strani
    return re.sub(r"^[/!#?\s]+", "", t)        # un "/" o "!" iniziale sarebbe un comando


def invia(testo):
    subprocess.run(["tmux", "send-keys", "-t", PANE, "-l", testo])
    time.sleep(0.15)
    subprocess.run(["tmux", "send-keys", "-t", PANE, "Enter"])


def main():
    subprocess.run(["tmux", "has-session", "-t", PANE.split(":")[0]], check=True)
    pre = []  # ultimi frame prima dello start
    parlato, silenzio, forte, rumore, ultimo_parla = [], 0, 0, 0.003, 0.0
    in_voce = False
    print(f"Ascolto attivo → {PANE}. Parla quando vuoi.", flush=True)
    with sd.InputStream(samplerate=RATE, channels=1, blocksize=FRAME, dtype="float32") as s:
        calib = time.time() + 1.0
        while True:
            data, _ = s.read(FRAME)
            x = data[:, 0]
            now = time.time()
            if claude_parla():
                ultimo_parla = now
            if now - ultimo_parla < TAIL_S:       # mezzo duplex: scarta tutto, azzera lo stato
                if in_voce:
                    print("   (Claude ha iniziato a parlare: scarto)", flush=True)
                pre.clear(); parlato.clear(); in_voce = False; forte = silenzio = 0
                continue
            lvl = rms(x)
            thr = max(rumore * START_RATIO, MIN_START_RMS)
            if not in_voce:
                if lvl < thr:
                    rumore = 0.98 * rumore + 0.02 * lvl
                if now < calib:
                    continue
                pre.append(x); pre[:] = pre[-(PRE_MS // FRAME_MS):]
                forte = forte + 1 if lvl > thr else 0
                if forte >= START_FRAMES:
                    in_voce, silenzio, parlato = True, 0, list(pre)
                    print("… ti sento", flush=True)
            else:
                parlato.append(x)
                silenzio = 0 if lvl > thr * 0.6 else silenzio + FRAME_MS
                durata = len(parlato) * FRAME_MS
                if silenzio >= END_MS or durata >= MAX_MS:
                    in_voce, forte = False, 0
                    audio = np.concatenate(parlato); parlato.clear(); pre.clear()
                    if durata - silenzio < MIN_MS:
                        print(f"   (troppo breve: {durata - silenzio} ms di voce)", flush=True)
                        continue
                    picco = float(np.max(np.abs(audio)))
                    t0 = time.time()
                    testo = pulisci(trascrivi(audio))
                    print(f"[{time.time()-t0:.1f}s, picco {picco:.3f}] «{testo}»", flush=True)
                    if len(testo) < 2 or ALLUCINAZIONI.search(testo):
                        continue
                    if menu_aperto():
                        print("   (Claude aspetta una conferma: non invio)", flush=True)
                        continue
                    invia(testo)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAscolto fermato.")
