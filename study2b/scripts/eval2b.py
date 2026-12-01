"""Run one Study 2b cell, like `inspect eval`, but first register models newer than Inspect's built-in model database
(GPT-6.2 Sol, Gemini 4 Neon) by copying their predecessors' entries. Inspect applies --model-cost-config before it loads
the task and rejects a cost entry for a model it doesn't know, so this must happen first.

    python runs/study2b/eval2b.py <source> <timing> <items.csv> <model> <log-dir>
"""
import sys

from inspect_ai import eval as inspect_eval
from inspect_ai.model import get_model_info, set_model_info

from nullprime.study2b_eval import study2b

NEWER = {"openai/gpt-6.2-sol": ("openai/gpt-6.1-sol", "GPT-6.2 Sol"),
         "google/gemini-4-neon": ("google/gemini-4-argon", "Gemini 4 Neon")}
for name, (sibling, label) in NEWER.items():
    if get_model_info(name) is None:
        set_model_info(name, get_model_info(sibling).model_copy(update={"model": label, "release_date": None}))

source, timing, items, model, log_dir = sys.argv[1:6]
logs = inspect_eval(study2b(source=source, timing=timing, items=items), model=model, max_connections=2, max_samples=2,
                    cost_limit=0.75, timeout=600, retry_on_error=3, model_cost_config="costs-2b.yaml",
                    log_dir=log_dir, display="plain")
print(logs[0].location, logs[0].status)
