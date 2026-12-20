#!/bin/bash
# Stop hook: legge ad alta voce l'ultima risposta con Kokoro locale (porta 8880).
# Per spegnere: touch ~/.parla-con-claude.off
[ -f "$HOME/.parla-con-claude.off" ] && exit 0
in=$(cat)
msg=$(echo "$in" | jq -r '.last_assistant_message // empty')
if [ -z "$msg" ]; then
  tp=$(echo "$in" | jq -r '.transcript_path // empty')
  [ -f "$tp" ] && msg=$(cat "$tp" | jq -rs '[.[] | select(.type=="assistant")][-1].message.content | map(select(.type=="text").text) | join(" ")' 2>/dev/null)
fi
# via markdown/codice/link, max 500 caratteri
msg=$(printf '%s' "$msg" | sed -E 's/```[^`]*```//g; s/`//g; s/\*+//g; s/#+ //g; s/\[([^]]*)\]\([^)]*\)/\1/g' | tr '\n' ' ' | cut -c1-500)
[ -z "${msg// /}" ] && exit 0
[ -f /tmp/risposta.pid ] && kill "$(cat /tmp/risposta.pid)" 2>/dev/null
pkill -x afplay 2>/dev/null
nohup "$(dirname "$0")/leggi-risposta-play.sh" "$msg" >/dev/null 2>&1 &
exit 0
