# Voidwalker-AT Scoop Bucket

Official Scoop bucket for **ULVO** and **UTAVO** (Windows x64).

## Distribution Channels Overview

| Product | GitHub Releases (Installer / Portable ZIP) | Scoop (Windows x64) | WinGet | Python Wheel / Linux CLI |
|---|---|---|---|---|
| **ULVO v1.5.1** | [v1.5.1 Release](https://github.com/Voidwalker-AT/ULVO/releases/tag/v1.5.1) (`setup.exe` + `portable.zip`) | Published (`voidwalker/ulvo` `1.5.1`) | Submitted, pending review ([PR #503310](https://github.com/microsoft/winget-pkgs/pull/503310)) | Linux Ubuntu x64 CLI pilot only (no Linux GUI) |
| **UTAVO v1.2.0** | [v1.2.0 Release](https://github.com/Voidwalker-AT/UTAVO/releases/tag/v1.2.0) (`setup.exe`, `portable.zip`, `.whl`, `.tar.gz`) | Published (`voidwalker/utavo` `1.2.0`, standalone — no ULVO required) | Submitted, pending review ([PR #503311](https://github.com/microsoft/winget-pkgs/pull/503311)) | Direct GitHub wheel install (PyPI out of scope); Ubuntu x64 native CLI qualified |

## Install & Upgrade via Scoop

```powershell
scoop bucket add voidwalker https://github.com/Voidwalker-AT/scoop-bucket
scoop install voidwalker/ulvo
scoop install voidwalker/utavo
```

Verify installed binary versions (do not rely solely on `scoop list`):

```powershell
ulvo --version   # Expected: ulvo 1.5.1
```

## Direct UTAVO Python Wheel Installation (Windows & Linux, No PyPI Required)

```bash
pip install https://github.com/Voidwalker-AT/UTAVO/releases/download/v1.2.0/utavo-1.2.0-py3-none-any.whl
utavo --version
```

## Recovery Procedure for Affected Scoop ULVO Installs (`caa5b920`)

If you installed `ulvo` from commit `caa5b920ddbfa8d4f5b7fa8f23018cbff59a5d39`, Scoop metadata may report `1.5.1` while `ulvo --version` reports `ulvo 1.4.0` because `architecture.64bit` still pointed to `v1.4.0`.

Recover safely without affecting your projects or vault:

```powershell
scoop update
scoop uninstall ulvo
scoop cache rm ulvo
scoop install voidwalker/ulvo
ulvo --version   # Must output: ulvo 1.5.1
```

## Manifest Validation

Run the bucket validator to ensure `architecture.64bit` matches the manifest version with no contradictory top-level fields:

```bash
python scripts/validate-manifests.py --verify-binaries
```
