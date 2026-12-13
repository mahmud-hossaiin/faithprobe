"""Recompute results/*.json from the saved per-question files, without re-running any model.

python scripts/resummarise.py results/*_items.jsonl
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from faithprobe.runner import resummarise  # noqa: E402

for path in sys.argv[1:]:
    out = Path(path.replace("_items.jsonl", ".json"))
    out.write_text(json.dumps(resummarise(path), indent=2))
    print("updated", out)
