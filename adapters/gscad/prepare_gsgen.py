# -*- coding: utf-8 -*-
"""Prepare GsGen runtime next to the shipped GsGen.exe using DLLs from the local GSCAD install.

Users only need the three base applications (GSCAD, Revit, AutoCAD) + Python:
  * ``GsGen.exe`` is shipped in ``gsgen/bin/`` (compiled from ``gsgen/*.cs``);
  * GSCAD's own runtime DLLs (``GsData64.dll``, MFC 9.0) are **not** redistributed;
    this script copies them from ``%GSCAD_HOME%`` (default ``C:\\GSCAD``) next to GsGen.exe.

Usage:
    python prepare_gsgen.py [--gscad C:\\GSCAD] [--check-only]

Exit code 0 = ready (GsGen.exe + DLLs present, usage banner prints).
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, "gsgen", "bin")
GSGEN = os.path.join(BIN, "GsGen.exe")


def _find_gscad(explicit=None):
    for cand in (explicit, os.environ.get("GSCAD_HOME"), r"C:\GSCAD"):
        if cand and os.path.isdir(cand):
            return cand
    return None


def _find_gdata(gscad):
    """prefer the 64-bit GsData64.dll that matches GsGen.exe (RevitCAD x64), then the root copy."""
    cands = []
    cands += glob.glob(os.path.join(gscad, "RevitCAD", "*", "x64", "GsData64.dll"))
    cands += [os.path.join(gscad, "GsData64.dll")]
    cands += glob.glob(os.path.join(gscad, "**", "GsData64.dll"), recursive=True)
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def prepare(gscad=None, check_only=False, verbose=True):
    gscad = _find_gscad(gscad)
    if not gscad:
        raise RuntimeError("GSCAD install not found; set GSCAD_HOME or pass --gscad")
    if not os.path.isfile(GSGEN):
        raise RuntimeError("missing %s (shipped GsGen.exe not found)" % GSGEN)
    copied = []
    if not check_only:
        os.makedirs(BIN, exist_ok=True)
        gd = _find_gdata(gscad)
        if not gd:
            raise RuntimeError("GsData64.dll not found under %s" % gscad)
        dst = os.path.join(BIN, "GsData64.dll")
        shutil.copyfile(gd, dst)
        copied.append((gd, dst))
        mfc_dir = os.path.join(gscad, "Microsoft.VC90.MFC")
        if os.path.isdir(mfc_dir):
            for fn in ("mfc90.dll", "mfc90u.dll", "mfcm90.dll", "mfcm90u.dll"):
                src = os.path.join(mfc_dir, fn)
                if os.path.isfile(src):
                    shutil.copyfile(src, os.path.join(BIN, fn))
                    copied.append((src, os.path.join(BIN, fn)))
    # verify: running without arguments prints "usage: GsGen.exe <cmdfile>"
    p = subprocess.run([GSGEN], capture_output=True, timeout=30, cwd=BIN)
    out = (p.stdout or b"").decode("gbk", "replace") + (p.stderr or b"").decode("gbk", "replace")
    ok = "usage" in out.lower()
    if verbose:
        for s, d in copied:
            print("copied %s -> %s" % (s, d))
        print("GsGen.exe:", GSGEN)
        print("banner:", out.strip()[:160])
        print("READY" if ok else "NOT READY")
    return {"ok": ok, "gscad": gscad, "gsgen": GSGEN, "bin": BIN, "banner": out.strip(), "copied": len(copied)}


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--gscad", default=None)
    ap.add_argument("--check-only", action="store_true")
    a = ap.parse_args(argv)
    try:
        r = prepare(a.gscad, check_only=a.check_only)
    except Exception as e:
        print("ERROR:", e, file=sys.stderr)
        return 1
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
