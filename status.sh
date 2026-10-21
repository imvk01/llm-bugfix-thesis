#!/bin/sh
# Experiment progress at a glance. Usage: ./status.sh
cd "$(dirname "$0")"
echo "Run process:"; pgrep -fl "src/run.py" || echo "  not running"
echo "Ollama:"; curl -sf localhost:11434/api/ps >/dev/null && echo "  running, loaded: $(curl -s localhost:11434/api/ps | grep -o '"name":"[^"]*"' | cut -d\" -f4)" || echo "  not reachable (brew services start ollama)"
echo "Finished runs: $(ls results/raw 2>/dev/null | wc -l | tr -d ' ')  (local 7248, then API 4832)"
for m in coder_1.5b coder_3b coder_7b claude-haiku-5-5 gpt-5.4-mini-2026-03-17; do for c in C0 C1 C2 C3; do
  n=$(ls results/raw 2>/dev/null | grep -c "${m}__${c}__"); [ "$n" -gt 0 ] && echo "  $m $c: $n"
done; done
echo "Latest: $(ls -t results/raw 2>/dev/null | head -1)"
echo "Disk free: $(df -h . | awk 'NR==2{print $4}')"
