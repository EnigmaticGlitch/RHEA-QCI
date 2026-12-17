"""Compare a fresh run against archived quality and storage results."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("run", type=Path)
args = parser.parse_args()
reference = Path(__file__).resolve().parent / "recorded"
for policy in ("time", "channel", "planned", "full"):
    filename = f"layout-{policy}.json"
    original = json.loads((reference/filename).read_text())["rows"]
    current = json.loads((args.run/filename).read_text())["rows"]
    assert len(original) == len(current) == 192
    changes = 0
    largest_loss_change = 0
    for a,b in zip(original,current):
        for key in ("doc", "name", "answer", "doc_tokens", "bytes"):
            if a[key] != b[key]:
                raise ValueError(f"{policy} document {a['doc']} differs on {key}")
        changes += int(a["predicted"] != b["predicted"])
        largest_loss_change = max(largest_loss_change, abs(a["nll"] - b["nll"]))
    print(f"{policy}: {changes} changed predictions; largest absolute NLL change {largest_loss_change:.8g}")
