#!/bin/bash
# uso: genera.sh NOME  (nella cartella della pagina: up/*.jpg e prompt.txt)
N="${1:?manca il nome}"; IDS=()
# controlli prima di spendere crediti
[ -s prompt.txt ] || { echo "manca prompt.txt"; exit 1; }
grep -q '{{' prompt.txt && { echo "prompt.txt ha ancora campi {{...}} da compilare"; exit 1; }
ls up/ 2>/dev/null | grep -qE '(guida|traccia).*\.jpg$' || [ -n "$SENZA_GUIDA" ] || { echo "manca la guida in up/ (scripts/guida.py)"; exit 1; }
[ -n "$HIGGSFIELD_WORKSPACE" ] && { higgsfield workspace status | grep -q "$HIGGSFIELD_WORKSPACE" || { echo "workspace sbagliato: serve $HIGGSFIELD_WORKSPACE"; exit 1; }; }
for f in up/*.jpg; do id=$(higgsfield upload create "$f" --json | python3 -I -c "import json,sys;print(json.load(sys.stdin)['id'])") || exit 1; IDS+=(--image-references "$id"); done
higgsfield generate create nano_banana_3 --prompt "$(cat prompt.txt)" "${IDS[@]}" --aspect_ratio auto --resolution 4k --output_format png --wait --wait-timeout 9m --json > "$N.json" 2> "$N.err"; cat "$N.err"
U=$(python3 -I -c "
import json,sys;d=json.load(open(sys.argv[1]));d=d[0] if isinstance(d,list) else d
print(d.get('result_url') or '')" "$N.json"); echo "url: $U"; [ -n "$U" ] || exit 1; curl -sfo "$N.png" "$U"
uv run -q --with pillow python -I -c "
import sys
from PIL import Image
i=Image.open(sys.argv[1]+'.png').convert('RGB'); print(i.size); i.resize((1280,round(1280*i.height/i.width))).save('p_'+sys.argv[1]+'.jpg',quality=91)" "$N"
higgsfield workspace status
