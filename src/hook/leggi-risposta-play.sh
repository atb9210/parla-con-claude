#!/bin/bash
# Legge $1 frase per frase con Piper (fallback Kokoro): la prima parte appena pronta, le altre si generano mentre suona.
"${PARLA_DIR:-$HOME/parla-con-claude}/src/avvia-piper.sh" >/dev/null 2>&1
pf=/tmp/risposta.pid
echo $$ > "$pf"
d=$(mktemp -d /tmp/risposta.XXXXXX)
trap 'pkill -P $$ 2>/dev/null; rm -rf "$d"' EXIT
printf '%s' "$1" | sed -E 's/([.!?;:]) +/\1\
/g' > "$d/frasi"
grep -v '^ *$' "$d/frasi" > "$d/f2"
n=$(wc -l < "$d/f2" | tr -d ' ')
# generazione in ordine, una alla volta (in parallelo si rallentano a vicenda)
(
  i=0
  while IFS= read -r f; do
    i=$((i+1))
    if ! { jq -n --arg t "$f" '{text:$t}' |
        curl -sf -m 30 localhost:5005/synthesize -H 'Content-Type: application/json' -d @- -o "$d/$i.tmp"; }; then
      jq -n --arg t "$f" '{model:"kokoro",voice:"if_sara",input:$t,response_format:"wav",speed:1.3}' |
        curl -s -m 30 localhost:8880/v1/audio/speech -H 'Content-Type: application/json' -d @- -o "$d/$i.tmp"
    fi
    mv "$d/$i.tmp" "$d/$i.wav"
  done < "$d/f2"
) &
for i in $(seq 1 $n); do
  for _ in $(seq 1 300); do [ -f "$d/$i.wav" ] && break; sleep 0.1; done
  [ -f "$d/$i.wav" ] && afplay "$d/$i.wav"
done
