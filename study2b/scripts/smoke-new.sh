#!/usr/bin/env bash
# Smoke test of the three added models before registration: 1 fresh item per size, every cell. Not reported as results.
cd /c/Code/Projects/nullprime
for m in openai/gpt-6.2-sol google/gemini-4-neon anthropic/claude-fable-5-2; do
  bash runs/study2b/run.sh runs/study2b/items-smoke-70.csv runs/study2b/smoke-new-70 10 $m
  CELLS="W-cut D-cut E-cut S-cut S-room" bash runs/study2b/run.sh runs/study2b/items-smoke-15.csv runs/study2b/smoke-new-15 5 $m
  CELLS="S-cut S-room" bash runs/study2b/run.sh runs/study2b/items-smoke-10.csv runs/study2b/smoke-new-10 5 $m
done
