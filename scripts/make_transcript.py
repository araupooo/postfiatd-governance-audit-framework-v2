#!/usr/bin/env python3
"""Fresh-copy reproduction transcript.

Copies the pack (excluding .git/__pycache__) to a temp dir, runs
scripts/run_all.sh there, diffs regenerated outputs against the
committed outputs, and writes outputs/fresh-clone-reproduction.log
in the original pack. The transcript is excluded from manifest.json
to avoid a circular digest; SHA256SUMS covers it.
"""
import hashlib, json, pathlib, shutil, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parent.parent
lines = []
def emit(s=""): lines.append(s); print(s)
manifest = json.loads((root / "manifest.json").read_text())
emit("fresh-clone reproduction transcript")
emit(f"pinned_commit={manifest['pinned_commit']}")
emit(f"manifest_primary_digest={manifest['primary_digest']}")
emit(f"manifest.json sha256={hashlib.sha256((root/'manifest.json').read_bytes()).hexdigest()}")
with tempfile.TemporaryDirectory() as td:
    dest = pathlib.Path(td) / "pack"
    shutil.copytree(root, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", "run_all.log"))
    emit(f"copied_files={sum(1 for p in dest.rglob('*') if p.is_file())}")
    r = subprocess.run(["bash", "scripts/run_all.sh"], cwd=dest, text=True,
                       capture_output=True)
    emit("$ bash scripts/run_all.sh")
    ok_lines = [l for l in r.stdout.splitlines() if l.startswith("OK ")]
    for line in r.stdout.splitlines():
        if not line.startswith("OK "): emit(line)
    emit(f"digest OK lines: {len(ok_lines)}")
    if r.stderr: emit(r.stderr.rstrip())
    emit(f"run_all exit={r.returncode}")
    diffs = []
    for p in sorted((root / "outputs").iterdir()):
        if p.name in ("run_all.log", "fresh-clone-reproduction.log"): continue
        q = dest / "outputs" / p.name
        if not q.is_file() or q.read_bytes() != p.read_bytes(): diffs.append(p.name)
    emit(f"outputs diff (excluding run logs and transcript): "
         f"{'identical' if not diffs else diffs}")
    ok = r.returncode == 0 and not diffs
    emit(f"reproduction={'PASS' if ok else 'FAIL'}")
(root / "outputs/fresh-clone-reproduction.log").write_text("\n".join(lines) + "\n")
sys.exit(0 if ok else 1)
