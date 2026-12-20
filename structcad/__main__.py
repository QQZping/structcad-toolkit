# -*- coding: utf-8 -*-
"""Command line interface: python -m structcad <command> [options]

Commands:
  audit   <pdf> [--toc N] [--fill-low 0.55] [--sheet] [--min-font 4.5] [--json]
  render  <pdf> [--pages 1,2] [--out DIR] [--tag page] [--dpi 110] [--clip x0,y0,x1,y1]
  outline <pdf>
  parse   <gssap.txt> [--encoding gbk] [--keep-modesum] [-o out.json]
  docx    <review.docx> [--out DIR]
  qa      <qa_spec.json> [--base DIR] [--json]
  manifest <prj> [--since T] [--out FILE] [--metrics FILE] [--qa-report FILE] [--note TEXT]
  verify  <run_manifest.json> [--json]
  score   <dir> [--spec FILE] [--manifest FILE] [--out score.json] [--md score.md] [--min-score 60] [--json]
  mcp                      run the MCP stdio server
  agent   <op> [k=v ...]   call the elevated Windows UI agent (adapters/uia_agent)
  version
"""
import argparse
import json
import os
import sys


def _cmd_audit(args):
    from . import audit
    ign = tuple(int(x) for x in args.ignore_low_pages.split(",") if x.strip())
    res = audit.audit_all(args.pdf, toc_pages=args.toc, fill_low=args.fill_low,
                          ignore_low_pages=ign, text_low_min=args.text_low_min)
    if args.sheet:
        res["sheet"] = audit.audit_sheet(args.pdf, min_font=args.min_font)
        res["ok"] = res.get("ok", True) and res["sheet"]["ok"]
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print(audit.format_report(res))
    return 0 if res["ok"] else 1


def _cmd_render(args):
    from . import render
    pages = [int(x) for x in args.pages.split(",")] if args.pages else None
    clip = tuple(float(x) for x in args.clip.split(",")) if args.clip else None
    paths = render.render_pages(args.pdf, pages=pages, out_dir=args.out, tag=args.tag, dpi=args.dpi, clip=clip)
    for p in paths:
        print(p)
    return 0


def _cmd_outline(args):
    from . import render
    for it in render.outline(args.pdf):
        print("%3d | %s" % (it["page"], it["text"]))
    return 0


def _cmd_parse(args):
    from . import gssap
    with open(args.txt, "rb") as f:
        raw = f.read()
    txt = raw.decode(args.encoding, "replace")
    items = gssap.parse_gssap(txt)
    if not args.keep_modesum:
        items = gssap.drop_modesum(items)
    data = gssap.items_to_json(items)
    counts = {}
    for it in data:
        counts[it["type"]] = counts.get(it["type"], 0) + 1
    out = {"path": args.txt, "counts": counts, "items": data}
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
        print("written", args.output, counts)
    else:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


def _cmd_docx(args):
    from . import docx_review
    res = docx_review.extract(args.docx, out_dir=args.out)
    print(docx_review.to_text(res))
    return 0


def _cmd_qa(args):
    from . import qa
    spec = qa.load_spec(args.spec)
    base = os.path.dirname(os.path.abspath(args.spec))
    rep = qa.gate_many(spec, base_dir=args.base or base)
    if args.json:
        print(json.dumps({k: v for k, v in rep.items() if k != "detail"}, ensure_ascii=False, indent=1,
                         default=str))
    else:
        print(qa.format_report(rep))
    return 0 if rep["ok"] else 1


def _cmd_manifest(args):
    from . import provenance
    metrics = None
    if args.metrics:
        with open(args.metrics, "r", encoding="utf-8") as f:
            metrics = json.load(f)
    qa_rep = None
    if args.qa_report:
        with open(args.qa_report, "r", encoding="utf-8") as f:
            qa_rep = json.load(f)
    man = provenance.create_manifest(args.prj, since=args.since, out_path=args.out,
                                     metrics=metrics, qa_report=qa_rep, note=args.note or "")
    print(json.dumps({k: v for k, v in man.items() if k not in ("outputs", "model_files")},
                     ensure_ascii=False, indent=1))
    for o in man["outputs"]:
        print("  %-34s exists=%s size=%-9s fresh=%s" % (o["name"], o.get("exists"), o.get("size"), o.get("fresh")))
    md = man["model"]
    print("MODEL:", "PASS" if md["ok"] else "FAIL",
          "(prj_fresh=%s gsp_fresh=%s new_gsgen=%s)" % (md["prj_fresh"], md["gsp_fresh"], md["gsgen_new"]))
    print("FRESH:", "PASS" if man["fresh_ok"] else "FAIL", "manifest:", man["manifest_path"])
    return 0 if man["fresh_ok"] else 1


def _cmd_verify(args):
    from . import provenance
    rep = provenance.verify_manifest(args.manifest)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        print(provenance.format_report(rep))
    return 0 if rep["ok"] else 1


def _cmd_score(args):
    from . import score
    spec = None
    if args.spec:
        with open(args.spec, "r", encoding="utf-8") as f:
            spec = json.load(f)
    rep = score.score_dir(args.dir, spec=spec, manifest=args.manifest, min_pass=args.min_score)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
    else:
        print(score.format_report(rep))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1)
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write(score.to_markdown(rep))
    return 0 if rep["pass"] else 1


def _cmd_supervise(args):
    from . import qa, supervise
    spec = qa.load_spec(args.spec) if args.spec else None
    if args.base:
        base = args.base
    elif args.spec:
        base = os.path.dirname(os.path.abspath(args.spec))
    else:
        base = args.dir
    metrics = None
    if args.metrics:
        with open(args.metrics, "r", encoding="utf-8") as f:
            metrics = json.load(f)
    sources = [x.strip() for x in args.sources.split(",") if x.strip()] if args.sources else None
    rep = supervise.supervise(args.dir, spec=spec, base_dir=base, manifest=args.manifest,
                               metrics=metrics, min_score=args.min_score, sources=sources,
                               strict=not args.no_strict)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(rep, f, ensure_ascii=False, indent=1, default=str)
    if args.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    else:
        print(supervise.format_report(rep))
    return 0 if rep["ok"] else 1


def _cmd_agent(args):
    kw = {}
    for a in args.kv:
        if "=" in a:
            k, v = a.split("=", 1)
            try:
                v = json.loads(v)
            except Exception:
                pass
            kw[k] = v
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    uia = os.path.join(root, "adapters", "uia_agent")
    if uia not in sys.path:
        sys.path.insert(0, uia)
    try:
        from ui import ui
    except Exception as e:
        print("uia client not available: %s" % e, file=sys.stderr)
        return 2
    print(json.dumps(ui(args.op, **kw), ensure_ascii=False, indent=1))
    return 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(prog="structcad", description="structcad-toolkit CLI")
    ap.add_argument("--version", action="version", version="structcad-toolkit 1.7.0")
    sub = ap.add_subparsers(dest="cmd")

    p = sub.add_parser("audit", help="audit a PDF for layout problems")
    p.add_argument("pdf")
    p.add_argument("--toc", type=int, default=None, help="number of TOC pages")
    p.add_argument("--fill-low", type=float, default=0.55)
    p.add_argument("--text-low-min", type=int, default=60)
    p.add_argument("--ignore-low-pages", default="1")
    p.add_argument("--sheet", action="store_true", help="also run drawing-sheet checks (frame/font/title block)")
    p.add_argument("--min-font", type=float, default=4.5, help="minimum font size in pt for --sheet (default 4.5)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=_cmd_audit)

    p = sub.add_parser("render", help="render PDF pages to PNG")
    p.add_argument("pdf")
    p.add_argument("--pages", default=None)
    p.add_argument("--out", default="renders")
    p.add_argument("--tag", default="page")
    p.add_argument("--dpi", type=int, default=110)
    p.add_argument("--clip", default=None)
    p.set_defaults(fn=_cmd_render)

    p = sub.add_parser("outline", help="print text preview of every page")
    p.add_argument("pdf")
    p.set_defaults(fn=_cmd_outline)

    p = sub.add_parser("parse", help="parse GSSAP text output to JSON")
    p.add_argument("txt")
    p.add_argument("--encoding", default="gbk")
    p.add_argument("--keep-modesum", action="store_true")
    p.add_argument("-o", "--output", default=None)
    p.set_defaults(fn=_cmd_parse)

    p = sub.add_parser("docx", help="extract review comments from a .docx")
    p.add_argument("docx")
    p.add_argument("--out", default=None)
    p.set_defaults(fn=_cmd_docx)

    p = sub.add_parser("qa", help="run the standard QA gate described by a qa_spec.json")
    p.add_argument("spec")
    p.add_argument("--base", default=None, help="base directory for relative paths (default: spec dir)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=_cmd_qa)

    p = sub.add_parser("manifest", help="create run_manifest.json and check model + GSSAP outputs are fresh")
    p.add_argument("prj", help="path to the GSCAD .prj file")
    p.add_argument("--since", default=None,
                   help="modeling start time, recorded BEFORE GsGen modeling (epoch seconds or YYYY-MM-DD[THH:MM:SS])")
    p.add_argument("--out", default=None, help="manifest path (default: next to .prj)")
    p.add_argument("--metrics", default=None, help="metrics JSON from results.collect_metrics")
    p.add_argument("--qa-report", default=None, help="QA report JSON")
    p.add_argument("--note", default="")
    p.set_defaults(fn=_cmd_manifest)

    p = sub.add_parser("verify", help="verify a run_manifest.json (freshness / hashes)")
    p.add_argument("manifest")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=_cmd_verify)

    p = sub.add_parser("score", help="objective deterministic score (0-100) of a deliverables directory")
    p.add_argument("dir", help="directory containing 01_*.zip and 02..06_*.pdf (or its out/ subdir)")
    p.add_argument("--spec", default=None, help="optional score spec JSON (min_pages / required_text / fill_low ...)")
    p.add_argument("--manifest", default=None, help="optional run_manifest.json path for provenance points")
    p.add_argument("--out", default=None, help="write the JSON report to this path")
    p.add_argument("--md", default=None, help="write a Markdown report to this path")
    p.add_argument("--min-score", type=float, default=60.0, help="pass threshold, default 60")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=_cmd_score)

    p = sub.add_parser("supervise", help="supervise a deliverables directory (files, layout, integrity, provenance, score)")
    p.add_argument("dir", help="directory containing 01_*.zip and 02..06_*.pdf (or its out/ subdir)")
    p.add_argument("--spec", default=None, help="optional qa_spec.json (thresholds, per-file checks, provenance manifest)")
    p.add_argument("--base", default=None, help="base directory for relative paths in spec (default: spec dir or dir)")
    p.add_argument("--manifest", default=None, help="run_manifest.json for provenance verification")
    p.add_argument("--metrics", default=None, help="metrics JSON for the number trace (default: from manifest)")
    p.add_argument("--min-score", type=float, default=60.0, help="score threshold for the score check, default 60")
    p.add_argument("--sources", default=None,
                   help="comma separated files/dirs used as source corpus for the number trace "
                        "(default: project data/, metrics and the GSSAP project dir)")
    p.add_argument("--no-strict", action="store_true",
                   help="use qa_spec thresholds instead of the strict defaults (fill 0.55, cover/TOC exempt, 0 collisions)")
    p.add_argument("--out", default=None, help="write the JSON report to this path")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=_cmd_supervise)

    p = sub.add_parser("mcp", help="run MCP stdio server")
    p.set_defaults(fn=lambda a: (__import__("structcad.mcp_server", fromlist=["main"]).main(), 0)[1])

    p = sub.add_parser("agent", help="call the elevated Windows UI agent")
    p.add_argument("op")
    p.add_argument("kv", nargs="*")
    p.set_defaults(fn=_cmd_agent)

    args = ap.parse_args(argv)
    if not getattr(args, "fn", None):
        ap.print_help()
        return 0
    return args.fn(args) or 0


if __name__ == "__main__":
    sys.exit(main())
