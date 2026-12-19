# -*- coding: utf-8 -*-
"""Run the template pipeline: generate all deliverables, then enforce the QA gate.

Usage:
    python run_all.py [--out DIR]

Exit code 0 = every file generated and QA gate PASS; 1 = generation or gate failure.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import gen_calc  # noqa: E402
import gen_sheet  # noqa: E402
from structcad import qa  # noqa: E402


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    args = ap.parse_args(argv)
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)

    gen_calc.build(os.path.join(out, "02_计算书.pdf"), HERE)
    gen_sheet.build(os.path.join(out, "04_施工图_模板图.pdf"), HERE)

    spec = qa.load_spec(os.path.join(HERE, "qa_spec.json"))
    # rewrite relative "out/..." paths to the actual output directory
    for item in spec["files"]:
        p = item["path"].replace("\\", "/")
        if p.startswith("out/"):
            item["path"] = os.path.join(out, p[4:])
    rep = qa.gate_many(spec, base_dir=HERE)
    print(qa.format_report(rep))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
