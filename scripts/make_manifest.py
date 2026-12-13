#!/usr/bin/env python3
"""Write manifest.json + SHA256SUMS.

manifest.json lists every pack file except itself, SHA256SUMS,
outputs/run_all.log and outputs/fresh-clone-reproduction.log (the
transcript records the manifest digest, so including it would be
circular). primary_digest is the SHA-256 of the sorted
"<sha256>  <path>" lines of the manifest entries.
SHA256SUMS lists every file except itself and outputs/run_all.log.
"""
import hashlib, json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
EXCLUDE_MANIFEST = {"manifest.json", "SHA256SUMS", "outputs/run_all.log",
                    "outputs/fresh-clone-reproduction.log"}
EXCLUDE_SUMS = {"SHA256SUMS", "outputs/run_all.log"}
def files():
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                  if p.is_file() and "__pycache__" not in p.parts
                  and ".git" not in p.parts)
def sha(rel): return hashlib.sha256((root / rel).read_bytes()).hexdigest()
entries = [{"path": r, "sha256": sha(r), "bytes": (root / r).stat().st_size}
           for r in files() if r not in EXCLUDE_MANIFEST]
primary = hashlib.sha256("".join(f"{e['sha256']}  {e['path']}\n" for e in entries).encode()).hexdigest()
manifest = {"pinned_commit": "0085a1ff885d6a446369cf73a4430f75af22be55",
            "primary_digest": primary, "file_count": len(entries), "files": entries}
(root / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
sums = "".join(f"{sha(r)}  {r}\n" for r in files() if r not in EXCLUDE_SUMS)
(root / "SHA256SUMS").write_text(sums)
print(f"manifest entries={len(entries)} primary_digest={primary}")
print(f"manifest.json sha256={sha('manifest.json')}")
print(f"SHA256SUMS entries={sums.count(chr(10))} sha256={sha('SHA256SUMS')}")
