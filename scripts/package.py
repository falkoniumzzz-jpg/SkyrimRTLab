"""Combine the Community Shaders (rt-vulkan) AIO and the CER release into one MO2 archive.

Usage: python scripts/package.py --cs-dist DIR --cer-zip FILE --out FILE
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

REQUIRED = [
    "SKSE/Plugins/CommunityShaders.dll",
    "SKSE/Plugins/CreationEngineRaytracing.dll",
    "Shaders/Features/Raytracing.ini",
]
DOCS_DIR = "FalkosLichtspiel Docs"


def extract(archive: Path, target: Path):
    target.mkdir(parents=True, exist_ok=True)
    if archive.suffix.lower() == ".zip":
        with zipfile.ZipFile(archive) as z:
            z.extractall(target)
    else:
        subprocess.run(["7z", "x", "-y", f"-o{target}", str(archive)], check=True, stdout=subprocess.DEVNULL)
    # Archives that wrap everything in a single "Data" folder: use its content.
    entries = [p for p in target.iterdir()]
    if len(entries) == 1 and entries[0].is_dir() and entries[0].name.lower() == "data":
        return entries[0]
    return target


def digest(p: Path):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cs-dist", required=True, type=Path)
    ap.add_argument("--cer-zip", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--docs", type=Path, nargs="*", default=[])
    a = ap.parse_args()

    aio = sorted(p for p in a.cs_dist.rglob("*") if p.is_file() and p.name.startswith("CommunityShaders_AIO-")
                 and p.suffix.lower() in (".7z", ".zip"))
    if len(aio) != 1:
        sys.exit(f"Expected exactly one CommunityShaders_AIO archive, found: {[p.name for p in aio]}")
    work = a.out.parent / "_pkg"
    shutil.rmtree(work, ignore_errors=True)
    cs_root = extract(aio[0], work / "cs")
    cer_root = extract(a.cer_zip, work / "cer")

    stage = work / "stage"
    shutil.copytree(cs_root, stage)
    conflicts = []
    for p in sorted(cer_root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(cer_root)
        dest = stage / rel
        if dest.exists() and digest(dest) != digest(p):
            conflicts.append(rel.as_posix())
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dest)  # CER wins: it is the newer, paired backend

    missing = [r for r in REQUIRED if not (stage / r).is_file()]
    if missing:
        sys.exit(f"Missing in package: {missing}")

    report = {"cs_archive": aio[0].name, "cer_archive": a.cer_zip.name, "overwritten_by_cer": conflicts}
    docs = stage / DOCS_DIR
    docs.mkdir(parents=True, exist_ok=True)
    for d in a.docs:
        shutil.copy2(d, docs / d.name)
    (docs / "package-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    a.out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        for p in sorted(stage.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(stage).as_posix())
    with zipfile.ZipFile(a.out) as z:
        if z.testzip():
            sys.exit("Corrupt output archive")
        names = z.namelist()
    if any(n.lower().startswith("data/") for n in names):
        sys.exit("Archive must have game files at its root (MO2 layout)")
    print(json.dumps(report, indent=2))
    print(f"{a.out.name}: {len(names)} files, {a.out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
