#!/usr/bin/env python3
"""Generate/verify the pinned-source citation inventory (stdlib only).

Usage:
  pinned_inventory.py --src <postfiatd checkout> [--out outputs/pinned-inventory.json]
  pinned_inventory.py --src <checkout> --check outputs/pinned-inventory.json

Check mode regenerates the inventory and diffs it against the committed
file, excluding the volatile `files_scanned` count (checkout contents
vary with .git state and sparse-checkout choices). Exit 2 = UNTESTABLE
(source absent), exit 1 = mismatch, exit 0 = match / written.
"""
import argparse, hashlib, json, pathlib, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
# control, path, start, end, expected substring inside the cited range
CITATIONS = [
 ("C00","include/xrpl/protocol/SystemParameters.h",83,88,"postFixAmendmentMajorityCalcThreshold"),
 ("C00","src/xrpld/app/misc/detail/AmendmentTable.cpp",325,341,"computeThreshold"),
 ("C00","src/xrpld/app/misc/detail/AmendmentTable.cpp",359,377,"it->second > threshold_"),
 ("C01","src/xrpld/core/Config.h",247,248,"AMENDMENT_MAJORITY_TIME"),
 ("C01","src/xrpld/core/detail/Config.cpp",895,899,"15 minutes"),
 ("C01","src/xrpld/app/misc/detail/AmendmentTable.cpp",884,924,"tfLostMajority"),
 ("C02","src/xrpld/app/ledger/Ledger.h",426,429,"FLAG_LEDGER_INTERVAL = 256"),
 ("C03","src/xrpld/app/misc/detail/AmendmentTable.cpp",600,624,"[veto_amendments]"),
 ("C03","src/xrpld/app/misc/detail/AmendmentTable.cpp",735,759,"AmendmentTableImpl::unVeto"),
 ("C04","src/xrpld/app/misc/detail/AmendmentTable.cpp",646,649,"Unknown amendments are effectively vetoed"),
 ("C05","docs/AmendmentDevelopment.md",75,91,"DefaultYes"),
 ("C06","src/xrpld/app/misc/detail/ValidatorList.cpp",1898,1934,"effectiveUnlSize * 0.67f"),
 ("C07","src/xrpld/app/misc/detail/ValidatorList.cpp",1859,1896,"disable quorum"),
 ("C08","src/xrpld/app/misc/detail/ValidatorList.cpp",197,215,"listThreshold_"),
 ("C09","src/xrpld/app/misc/Manifest.h",66,77,"higher sequence number"),
 ("C10","src/xrpld/app/misc/Manifest.h",133,141,"revoked"),
 ("C11","src/xrpld/app/misc/NegativeUNLVote.h",50,78,"negativeUNLMaxListed"),
 ("C12","docs/Exclusions.md",5,5,"67% by default"),
 ("C12","docs/Exclusions.md",41,41,"one every 10 ledgers"),
 ("C13","src/xrpld/app/misc/FeeVoteImpl.cpp",69,86,"most voted value"),
 ("C12","docs/Exclusions.md",5,5,"67% by default"),
 ("C12","docs/Exclusions.md",41,41,"one every 10 ledgers"),
 ("C13","src/xrpld/app/misc/FeeVoteImpl.cpp",195,243,"isTrusted"),
 ("C14","src/xrpld/app/tx/detail/Transactor.cpp",444,447,"Transactor::payFee"),
 ("C14","src/xrpld/app/tx/detail/Transactor.cpp",1415,1420,"ctx_.destroyXRP(fee)"),
 ("C14","src/xrpld/app/tx/detail/ApplyContext.h",128,132,"rawDestroyXRP"),
 ("C14","src/xrpld/app/ledger/Ledger.h",232,236,"info_.drops -= fee"),
 ("C16","docs/DeploymentWorkflows.md",85,85,"max-parallel: 1"),
 ("C17","src/xrpld/app/tx/detail/Change.cpp",355,371,"setAmendmentBlocked"),
 ("C18","src/xrpld/app/misc/detail/AmendmentTable.cpp",297,302,"one-way switch"),
 ("C18","src/xrpld/app/misc/detail/AmendmentTable.cpp",761,770,"s.enabled = true"),
 ("C18","docs/RELEASE.md",79,87,"Rollback"),
]

def blob_sha1(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def generate(src):
    files_scanned = 0
    for sub in ("src", "include", "docs"):
        base = src / sub
        if base.is_dir():
            files_scanned += sum(1 for p in base.rglob("*") if p.is_file())
    entries = []
    for control, rel, a, b, needle in CITATIONS:
        data = (src / rel).read_bytes()
        lines = data.decode("utf-8", "replace").splitlines()
        excerpt = "\n".join(lines[a-1:b]) + "\n"
        entries.append({
            "control": control, "path": rel, "lines": f"{a}-{b}",
            "expected_substring": needle, "substring_found": needle in excerpt,
            "excerpt_sha256": hashlib.sha256(excerpt.encode()).hexdigest(),
            "file_sha256": hashlib.sha256(data).hexdigest(),
            "file_blob_sha1": blob_sha1(data), "file_bytes": len(data),
            "file_lines": len(lines)})
    return {"pinned_commit": PIN, "files_scanned": files_scanned,
            "citation_count": len(entries), "citations": entries}

def strip_volatile(obj):
    obj = dict(obj); obj.pop("files_scanned", None); return obj

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--src", required=True)
    ap.add_argument("--out"); ap.add_argument("--check")
    args = ap.parse_args(); src = pathlib.Path(args.src)
    if not (src / "src/xrpld/app/misc/detail/AmendmentTable.cpp").is_file():
        print("UNTESTABLE: pinned source not found at --src"); return 2
    inv = generate(src)
    bad = [e for e in inv["citations"] if not e["substring_found"]]
    for e in inv["citations"]:
        print(f"{e['control']} {e['path']}:{e['lines']} found={e['substring_found']} "
              f"excerpt_sha256={e['excerpt_sha256']}")
    print(f"citations={inv['citation_count']} files_scanned={inv['files_scanned']} "
          f"pinned_commit={PIN}")
    if bad:
        print(f"FAIL: {len(bad)} citation(s) missing expected substring"); return 1
    if args.check:
        committed = json.loads(pathlib.Path(args.check).read_text())
        if strip_volatile(committed) != strip_volatile(inv):
            print("FAIL: pinned inventory diff (excluding files_scanned)"); return 1
        print("pinned inventory diff (excluding files_scanned): identical"); return 0
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(inv, indent=2, sort_keys=True) + "\n")
        print(f"wrote {args.out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
