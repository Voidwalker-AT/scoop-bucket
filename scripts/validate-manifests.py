#!/usr/bin/env python3
"""Validate Scoop bucket manifests against architecture precedence and version-skew defects."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ALLOWED_ARCHES = {"64bit"}

def validate_manifest(path: Path, verify_binaries: bool = False) -> list[str]:
    errors: list[str] = []
    data = json.loads(path.read_text(encoding="utf-8"))
    version = data.get("version")
    if not version:
        errors.append(f"{path.name}: missing version")
        return errors

    arch = data.get("architecture")
    if not isinstance(arch, dict) or "64bit" not in arch:
        errors.append(f"{path.name}: must declare architecture.64bit")
        return errors

    extra_arches = set(arch.keys()) - ALLOWED_ARCHES
    if extra_arches:
        errors.append(f"{path.name}: unsupported architectures advertised: {sorted(extra_arches)}")

    arch64 = arch["64bit"]
    eff_url = arch64.get("url")
    eff_hash = arch64.get("hash")
    if not eff_url or not eff_hash:
        errors.append(f"{path.name}: architecture.64bit must define both url and hash")
        return errors

    # Detect redundant or contradictory top-level url/hash
    if "url" in data:
        if data["url"] != eff_url:
            errors.append(f"{path.name}: contradictory top-level url vs architecture.64bit.url")
        else:
            errors.append(f"{path.name}: redundant top-level url alongside architecture.64bit.url")
    if "hash" in data:
        if data["hash"] != eff_hash:
            errors.append(f"{path.name}: contradictory top-level hash vs architecture.64bit.hash")
        else:
            errors.append(f"{path.name}: redundant top-level hash alongside architecture.64bit.hash")

    # Selected release URL must match manifest version
    if f"/v{version}/" not in eff_url or f"v{version}" not in eff_url:
        errors.append(f"{path.name}: effective x64 url ({eff_url}) does not match version {version}")

    # UTAVO must remain standalone (no mandatory ULVO dependency)
    if path.name == "utavo.json":
        deps = data.get("depends")
        if deps and "ulvo" in json.dumps(deps).lower():
            errors.append("utavo.json: must not declare mandatory dependency on ulvo")

    if verify_binaries and not errors:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            zf_path = td_path / "artifact.zip"
            urllib.request.urlretrieve(eff_url, zf_path)
            actual_sha = hashlib.sha256(zf_path.read_bytes()).hexdigest()
            if actual_sha.lower() != eff_hash.lower():
                errors.append(f"{path.name}: SHA-256 mismatch ({actual_sha} != {eff_hash})")
            elif path.name == "ulvo.json":
                with zipfile.ZipFile(zf_path) as zf:
                    zf.extractall(td_path / "ext")
                exe = next((td_path / "ext").rglob("ulvo.exe"), None)
                if not exe:
                    errors.append("ulvo.json: ulvo.exe not found in archive")
                else:
                    ver_out = subprocess.check_output([str(exe), "--version"], text=True).strip()
                    if version not in ver_out:
                        errors.append(f"ulvo.json: binary version mismatch ({ver_out!r} does not contain {version!r})")
    return errors

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-binaries", action="store_true")
    args = parser.parse_args()
    bucket_dir = Path(__file__).resolve().parent.parent / "bucket"
    all_errors: list[str] = []
    for manifest in sorted(bucket_dir.glob("*.json")):
        errs = validate_manifest(manifest, verify_binaries=args.verify_binaries)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"OK: {manifest.name}")
    if all_errors:
        for e in all_errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
