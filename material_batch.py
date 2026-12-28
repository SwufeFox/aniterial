"""Report remaining work. The old font-only queue is retired."""
import csv
from pathlib import Path
rows = {r["name"]:r for r in csv.DictReader(Path("material/catalog.csv").open())}
for line in Path("material/redo.txt").read_text().splitlines():
    name, reference = line.split()
    if not (Path("refs") / rows[name]["icon"] / "jelly.txt").exists():
        print("Review needed", name, reference)
print("Unmapped", sum(not r["icon"] for r in rows.values()))
print("Use WORK.md and a fresh Codex subagent per icon. See GOAL.md.")
