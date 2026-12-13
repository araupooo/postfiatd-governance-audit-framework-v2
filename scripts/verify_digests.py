#!/usr/bin/env python3
"""Verify SHA256SUMS and manifest.json (incl. primary_digest). Stdlib only."""
import hashlib, json, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
def sha(rel): return hashlib.sha256((root / rel).read_bytes()).hexdigest()
bad = 0; checked = 0
for line in (root / "SHA256SUMS").read_text().splitlines():
    digest, rel = line.split("  ", 1); checked += 1
    ok = (root / rel).is_file() and sha(rel) == digest
    print(f"{'OK' if ok else 'FAIL'} {rel} {digest}")
    bad += 0 if ok else 1
manifest = json.loads((root / "manifest.json").read_text())
for e in manifest["files"]:
    checked += 1
    ok = (root / e["path"]).is_file() and sha(e["path"]) == e["sha256"]
    if not ok: print(f"FAIL manifest {e['path']}"); bad += 1
primary = hashlib.sha256("".join(f"{e['sha256']}  {e['path']}\n"
                                 for e in manifest["files"]).encode()).hexdigest()
print(f"primary_digest recorded={manifest['primary_digest']}")
print(f"primary_digest computed={primary} match={primary == manifest['primary_digest']}")
bad += 0 if primary == manifest["primary_digest"] else 1
print(f"checked={checked} failures={bad}")
sys.exit(1 if bad else 0)
