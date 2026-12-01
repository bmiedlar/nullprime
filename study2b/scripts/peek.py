"""Print one answer's tool calls and final text. Usage: peek.py <log-dir> <cell> <model-substring> <sample-id>"""
import pathlib, sys
from inspect_ai.log import read_eval_log
from inspect_ai.log import resolve_sample_attachments
d, cell, model, sid = sys.argv[1:5]
for path in sorted(pathlib.Path(d).glob("*.eval")):
    log = read_eval_log(str(path), header_only=True)
    a = log.eval.task_args
    if f"{a['source']}-{a['timing']}" != cell or model not in log.eval.model:
        continue
    log = read_eval_log(str(path))
    for s in log.samples:
        if s.id != sid:
            continue
        s = resolve_sample_attachments(s)
        for m in s.messages[1:]:
            if m.role == "assistant":
                for c in m.tool_calls or []:
                    print(f"  CALL {c.function}: {str(c.arguments)[:300]}")
                if m.text.strip():
                    print(f"  SAYS: {m.text[-1200:]}")
            elif m.role == "tool":
                print(f"  -> {m.text[:250]}")
            else:
                print(f"  USER: {m.text[:200]}")
