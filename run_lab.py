import json
from scenarios import build, SCENARIOS
from reconcile import reconcile
from model import partition_loop

res = {"kill_cancel_conformance": {}, "unknown_frame": {}}
for s in SCENARIOS:
    row = {}
    for label, op, documented in [("kill_as_reported", "kill", False), ("kill_documented", "kill", True), ("cancel", "cancel", None)]:
        t = build(s); before = {k: v.status for k, v in t.inv.items()}
        t.kill("p", documented) if op == "kill" else t.cancel("p")
        row[label] = reconcile(t, "p", op, before)
    res["kill_cancel_conformance"][s] = {k: (len(v), v) for k, v in row.items()}
workload = [[0x0000, 0x0400]] * 20 + [[0x0000, 0xFC07]] + [[0x0000, 0x0401]] * 20
for mode in ("reported", "guarded"):
    res["unknown_frame"][mode] = partition_loop(workload, mode)
    res["unknown_frame"][mode]["completed"] = len(res["unknown_frame"][mode]["completed"])
json.dump(res, open("results/measurements.json", "w"), indent=2); print(json.dumps(res, indent=2))
