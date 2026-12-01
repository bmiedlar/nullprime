#!/usr/bin/env bash
# Study 2b full run, registered at osf.io/f4uat. Each model runs all 15 cells (70, 15, 10 digits), cheapest first.
# Rerunning skips finished cells. Caps per size (total $200): 70 digits $150, 15 digits $30, 10 digits $20.
cd /c/Code/Projects/nullprime
MODELS=${MODELS:-"openai/gpt-6-luna anthropic/claude-haiku-5-5 openrouter/openai/gpt-oss-120b openrouter/deepseek/deepseek-v4-pro
  openai/gpt-6.1-sol openai/gpt-6.2-sol google/gemini-3.8-flash grok/grok-4.7 google/gemini-4-argon google/gemini-4-neon
  anthropic/claude-opus-5-5 anthropic/claude-fable-5-2"}
for m in $MODELS; do
  bash runs/study2b/run.sh runs/study2b/items-full-70.csv runs/study2b/full-70 150 $m
  CELLS="W-cut D-cut E-cut S-cut S-room" bash runs/study2b/run.sh runs/study2b/items-full-15.csv runs/study2b/full-15 30 $m
  CELLS="S-cut S-room" bash runs/study2b/run.sh runs/study2b/items-full-10.csv runs/study2b/full-10 20 $m
done
