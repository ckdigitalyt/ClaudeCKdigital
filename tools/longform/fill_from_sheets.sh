#!/usr/bin/env bash
# Fill an episode's picture folder with the reviewed pictures published under voice-test-results:sheets/<episode>/,
# keeping every picture already there. A newer but partial image cache can shadow the full one (restore-keys take the
# newest: paan/biyer_bhoj, 20 Dec 2026), which would repaint pictures that were already reviewed and paid for.
# The sidecar .txt prompts come along, so a shot whose "p" was edited since still repaints.
# usage: fill_from_sheets.sh EPISODE IMG_DIR
set -u
E="$1"; D="$2"
[ -n "$E" ] && [ -n "$D" ] || exit 0
# Pictures retouched by hand (tools/longform/retouched/<episode>/) win over every cache and every reviewed copy.
retouched() {
  local src; src="$(dirname "$0")/retouched/$E"
  [ -d "$src" ] || return 0
  mkdir -p "$D" && cp "$src"/*.jpg "$D"/ && echo "used $(ls "$src"/*.jpg | wc -l) retouched pictures for $E"
}
trap retouched EXIT
for k in 1 2 3; do git fetch -q --depth 1 origin voice-test-results && break; sleep 5; done || exit 0
T=$(mktemp -d)
git archive FETCH_HEAD "sheets/$E" 2>/dev/null | tar -x -C "$T" 2>/dev/null || { echo "no reviewed pictures for $E"; exit 0; }
mkdir -p "$D"
R="$(dirname "$0")/reviewed/$E.json"
n=0
for f in "$T/sheets/$E"/*; do
  b=$(basename "$f"); { [ "$b" = "_sheet.jpg" ] || [ -d "$f" ]; } && continue
  # a picture approved at review (reviewed/<episode>.json holds its sha1) always wins over whatever a cache holds
  ok=0; [ "${b##*.}" = jpg ] && grep -qs "$(sha1sum < "$f" | cut -d' ' -f1)" "$R" && ok=1
  if [ ! -e "$D/$b" ] || { [ $ok = 1 ] && ! cmp -s "$f" "$D/$b"; }; then cp "$f" "$D/$b"; n=$((n+1)); fi
done
echo "filled $n reviewed files into $D"
