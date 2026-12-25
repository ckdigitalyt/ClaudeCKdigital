# paint.sh EPISODE IDS EXTRA OUTDIR : paint, wait, fetch
cd /home/user/ClaudeCKdigital; G=repos/ckdigitalyt/ClaudeCKdigital; W=$G/actions/workflows/paint-episode.yml
P=$(gh api "$W/runs?per_page=1" -q '.workflow_runs[0].id'); gh api -X POST $W/dispatches -f ref=main -f "inputs[episode]=$1" -f "inputs[only]=$2" -f "inputs[extra_neurons]=$3"; R=$P; for i in $(seq 40); do sleep 6; R=$(gh api "$W/runs?per_page=1" -q '.workflow_runs[0].id'); [ "$R" != "$P" ] && break; done; [ "$R" = "$P" ] && { echo "no new run listed yet: do not resend"; exit 1; }
for i in $(seq 60); do [ "$(gh api $G/actions/runs/$R -q .status)" = completed ] && break; sleep 4; done
J=$(gh api $G/actions/runs/$R/jobs -q '.jobs[0].id'); gh api $G/actions/jobs/$J/logs | grep -E "FAILED|done:|limit" | grep -v "36;1m" | cut -c30-200 | tail -4
git fetch -q origin voice-test-results; mkdir -p $4; git archive FETCH_HEAD sheets/$1 | tar x -C $4
