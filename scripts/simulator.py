#!/usr/bin/env python3
"""Deterministic governance simulator (stdlib only).

Model rules, each traced to the pinned source in docs/control-inventory.md:
- Amendment threshold (post-fix): max(1, floor(trusted_validations*67/100)),
  passes iff support > threshold (one-validator exception: >=).
  include/xrpl/protocol/SystemParameters.h:83-88;
  src/xrpld/app/misc/detail/AmendmentTable.cpp:325-341,359-377.
- Majority hold: 14 days from majority gain; losing majority restarts it.
  SystemParameters.h:88; AmendmentTable.cpp:884-924.
- Flag-ledger cadence: every 256 ledgers. Ledger.h:426.
  Virtual ledger close is 4 s, so one flag step is 1024 s.
- Validation quorum: max(ceil(0.67*effective_unl), ceil(0.60*unl)).
  src/xrpld/app/misc/detail/ValidatorList.cpp:1898-1934.
- Veto/un-veto persist until changed. AmendmentTable.cpp:735-759.
- Manifest rotation supersedes by sequence; sequence 0xFFFFFFFF revokes.
  src/xrpld/app/misc/Manifest.h:66-77,133-141.
- Enabled amendments cannot be disabled (one-way switch).
  AmendmentTable.cpp:297-302,761-770.

This is a vote-math model, not a node. No live network is observed.
"""
import csv, hashlib, io, json, math, pathlib, sys

FLAG_STEP_DAYS = 256 * 4 / 86400.0
HOLD_DAYS = 14.0

def threshold(trusted_validations):
    return max(1, (trusted_validations * 67) // 100)

def passes(support, trusted_validations):
    t = threshold(trusted_validations)
    if trusted_validations == 1:
        return support >= t
    return support > t

def quorum(unl, effective_unl=None):
    eff = unl if effective_unl is None else effective_unl
    return max(math.ceil(eff * 67 / 100), math.ceil(unl * 60 / 100))

def run(scn):
    unl = scn["unl"]; online = scn["initial"]["online"]; support = scn["initial"]["support"]
    events = sorted(scn["events"], key=lambda e: e["day"])
    ei = 0
    majority_since = None; enabled_day = None
    gains = losses = 0; held_at_loss = []
    validated = missed = flag_ledgers = 0
    rotations = revocations = vetoes = unvetoes = 0
    min_margin = None; trace = []
    steps = int(scn["duration_days"] / FLAG_STEP_DAYS) + 1
    for k in range(steps + 1):
        t = k * FLAG_STEP_DAYS
        while ei < len(events) and events[ei]["day"] <= t:
            e = events[ei]; ei += 1
            online = e.get("online", online); support = e.get("support", support)
            unl = e.get("unl", unl)
            if e["kind"] == "manifest_rotation": rotations += 1
            elif e["kind"] == "manifest_revocation": revocations += 1
            elif e["kind"] == "veto": vetoes += e.get("count", 0)
            elif e["kind"] == "unveto": unvetoes += e.get("count", 0)
            trace.append({"day": round(t, 4), "event": e["kind"], "note": e["note"],
                          "online": online, "support": support, "unl": unl})
        q = quorum(unl)
        margin = online - q
        min_margin = margin if min_margin is None else min(min_margin, margin)
        if online >= q: validated += 256
        else: missed += 256
        flag_ledgers += 1
        tv = online  # trusted validations received (model assumption, stated in docs)
        has = passes(support, tv)
        if enabled_day is None:
            if has and majority_since is None:
                majority_since = t; gains += 1
                trace.append({"day": round(t, 4), "event": "majority_gained",
                              "support": support, "trusted_validations": tv,
                              "threshold": threshold(tv)})
            elif not has and majority_since is not None:
                held_at_loss.append(round(t - majority_since, 4))
                majority_since = None; losses += 1
                trace.append({"day": round(t, 4), "event": "majority_lost",
                              "support": support, "trusted_validations": tv,
                              "threshold": threshold(tv)})
            elif has and majority_since is not None and t - majority_since >= HOLD_DAYS:
                enabled_day = t
                trace.append({"day": round(t, 4), "event": "enabled",
                              "support": support, "trusted_validations": tv,
                              "threshold": threshold(tv),
                              "support_fraction_of_unl": round(support / unl, 4)})
    return {
        "scenario_id": scn["id"], "title": scn["title"], "label": "SIMULATED",
        "duration_days": scn["duration_days"], "flag_ledgers": flag_ledgers,
        "ledgers_validated": validated, "ledgers_missed": missed,
        "final_unl": unl, "final_online": online, "final_support": support,
        "final_threshold": threshold(online), "final_quorum": quorum(unl),
        "min_quorum_margin": min_margin,
        "majority_gains": gains, "majority_losses": losses,
        "held_days_at_each_loss": held_at_loss,
        "enabled": enabled_day is not None,
        "enabled_day": None if enabled_day is None else round(enabled_day, 4),
        "vetoes": vetoes, "unvetoes": unvetoes,
        "manifest_rotations": rotations, "manifest_revocations": revocations,
        "rollback_attempts": 0, "rollback_failures": 0,
        "trace": trace,
    }

def main(argv):
    root = pathlib.Path(__file__).resolve().parent.parent
    outdir = pathlib.Path(argv[1]) if len(argv) > 1 else root / "outputs"
    outdir.mkdir(parents=True, exist_ok=True)
    results = []
    for path in sorted((root / "scenarios").glob("*.json")):
        scn = json.loads(path.read_text())
        res = run(scn); results.append((scn, res))
        blob = json.dumps(res, indent=2, sort_keys=True) + "\n"
        (outdir / f"{scn['id']}.json").write_text(blob)
        buf = io.StringIO(); wr = csv.writer(buf, lineterminator="\n")
        keys = [k for k in res if k != "trace"]
        wr.writerow(keys); wr.writerow([res[k] for k in keys])
        (outdir / f"{scn['id']}.csv").write_text(buf.getvalue())
        print(f"{scn['id']}: enabled={res['enabled']} enabled_day={res['enabled_day']} "
              f"gains={res['majority_gains']} losses={res['majority_losses']} "
              f"missed={res['ledgers_missed']} quorum={res['final_quorum']} "
              f"sha256={hashlib.sha256(blob.encode()).hexdigest()}")
    # matrix
    rows = []
    for scn, res in results:
        rows.append({"scenario_id": scn["id"], "title": scn["title"],
                     "severity": scn["severity"], "severity_reason": scn["severity_reason"],
                     "output_path": f"outputs/{scn['id']}.json",
                     "enabled": res["enabled"], "enabled_day": res["enabled_day"],
                     "majority_gains": res["majority_gains"], "majority_losses": res["majority_losses"],
                     "ledgers_missed": res["ledgers_missed"], "final_quorum": res["final_quorum"],
                     "min_quorum_margin": res["min_quorum_margin"]})
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "INFO": 3}
    rows.sort(key=lambda r: (order[r["severity"]], r["scenario_id"]))
    (outdir / "matrix.json").write_text(json.dumps(rows, indent=2, sort_keys=True) + "\n")
    buf = io.StringIO(); wr = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    wr.writeheader(); wr.writerows(rows)
    (outdir / "matrix.csv").write_text(buf.getvalue())
    print(f"matrix: {len(rows)} rows sha256="
          f"{hashlib.sha256((outdir/'matrix.json').read_bytes()).hexdigest()}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
