#!/usr/bin/env python3
"""CI checks (stdlib only): digests, pinned inventory diff excluding
files_scanned, pinned checks diff excluding files_scanned, and scenario
rerun diff against committed outputs.

Usage: ci_check.py [--pinned-src <postfiatd checkout>]
Without --pinned-src the pinned checks are reported UNTESTABLE and do
not pass vacuously: exit code 2.
"""
import argparse, filecmp, json, pathlib, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parent.parent
def run(cmd):
    print("+", " ".join(cmd)); r = subprocess.run(cmd, cwd=root, text=True,
                                                 capture_output=True)
    print(r.stdout, end=""); print(r.stderr, end="", file=sys.stderr)
    print(f"exit={r.returncode}"); return r.returncode
def strip(obj):
    if isinstance(obj, dict):
        return {k: strip(v) for k, v in obj.items() if k != "files_scanned"}
    return obj
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--pinned-src")
    args = ap.parse_args(); failures = 0
    failures += run([sys.executable, "scripts/verify_digests.py"]) != 0
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        failures += run([sys.executable, "scripts/simulator.py", str(td)]) != 0
        # build_controls reads pinned-checks.json from the output dir; seed the
        # committed copy (its own freshness is checked against pinned source below)
        (td / "pinned-checks.json").write_bytes(
            (root / "outputs/pinned-checks.json").read_bytes())
        failures += run([sys.executable, "scripts/build_controls.py", str(td)]) != 0
        diffs = []
        for p in sorted(td.iterdir()):
            if p.name == "pinned-checks.json": continue
            committed = root / "outputs" / p.name
            if not committed.is_file() or p.read_bytes() != committed.read_bytes():
                diffs.append(p.name)
        print(f"scenario rerun diff: {'identical' if not diffs else diffs}")
        failures += bool(diffs)
    if not args.pinned_src:
        print("UNTESTABLE: --pinned-src not supplied; pinned inventory/checks not verified")
        return 2 if not failures else 1
    failures += run([sys.executable, "scripts/pinned_inventory.py", "--src",
                     args.pinned_src, "--check", "outputs/pinned-inventory.json"]) != 0
    with tempfile.TemporaryDirectory() as td:
        failures += run([sys.executable, "scripts/pinned_checks.py", "--src",
                         args.pinned_src, "--out-dir", td]) != 0
        fresh = json.loads((pathlib.Path(td) / "pinned-checks.json").read_text())
        committed = json.loads((root / "outputs/pinned-checks.json").read_text())
        same = strip(fresh) == strip(committed)
        print(f"pinned checks diff (excluding files_scanned): {'identical' if same else 'DIFF'}")
        failures += not same
    print(f"ci failures={failures}")
    return 1 if failures else 0
if __name__ == "__main__":
    raise SystemExit(main())
