"""The fastest way to build each part, read from guides.txt. Shown on the site only after a block is finished.
Write guides from the drawing itself. Tournament drawings are private, so their guides describe features and leave out nearly all sizes."""
import os

def part_guides():
    """{question id: {"s": [steps], "w": what usually goes wrong}}"""
    out = {}
    for n, line in enumerate(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "guides.txt"), encoding="utf8"), 1):
        line = line.strip()
        if not line or line.startswith("#"): continue
        body, _, warn = line.partition(" || ")
        key, *steps = [x.strip() for x in body.split("|")]
        assert steps and all(steps) and warn.strip(), f"guides.txt line {n}: needs steps and a warning"
        if ":" in key:
            tid, p = key.split(":")
            key = f"t:{tid}:{p if p == 'ac' else 'p' + p}"
        else:
            key = "p:" + key
        assert key not in out, f"guides.txt line {n}: {key} is there twice"
        out[key] = {"s": steps, "w": warn.strip()}
    return out
