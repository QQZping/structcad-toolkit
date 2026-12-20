# -*- coding: utf-8 -*-
"""Minimal Model Context Protocol (MCP) server over stdio (JSON-RPC 2.0, newline-delimited).

Exposes the structcad toolkit as MCP tools:
  pdf_audit      layout QA of a PDF (overlap / blank / fill / kinsoku / optional TOC)
  pdf_render     render pages or clipped regions to PNG, or list page text outlines
  gssap_parse    parse GSSAP fixed-width GBK text output into structured JSON
  docx_review    extract review comments + screenshots from a .docx
  uia_agent      optional: talk to the elevated Windows UI agent (adapters/uia_agent)
  gscad_compute  optional: run the headless GSCAD/GSSAP pipeline (adapters/gscad)
  provenance_manifest / provenance_verify  run manifest creation and verification
  deliverable_score  objective deterministic 0-100 scoring of generated deliverables

No third-party MCP SDK is required; speak the protocol directly so the server can
run anywhere Python + the core dependencies are installed.

Run:  python -m structcad mcp
"""
import json
import os
import sys
import urllib.request

from . import __version__
from . import audit as _audit
from . import render as _render
from . import gssap as _gssap

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "structcad-toolkit"

TOOLS = [
    {
        "name": "pdf_audit",
        "description": "Audit a PDF for CJK layout problems: overlapping text spans / off-page text, "
                       "blank or low-text pages, low page fill ratio, kinsoku punctuation violations, "
                       "and optionally TOC printed-page vs actual-page mismatches. Returns JSON.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pdf": {"type": "string", "description": "path to the PDF file"},
                "toc_pages": {"type": "integer", "description": "number of TOC pages (omit to skip TOC check)"},
                "fill_low": {"type": "number", "description": "fill ratio threshold, default 0.55"},
                "text_low_min": {"type": "integer", "description": "min chars per page before TEXT-LOW flag, default 60"},
                "ignore_low_pages": {"type": "string", "description": "comma separated pages exempt from BLANK/TEXT-LOW, default '1' (cover)"},
            },
            "required": ["pdf"],
        },
    },
    {
        "name": "pdf_render",
        "description": "Render PDF pages (or a clipped region) to PNG files, or list page text outlines.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pdf": {"type": "string"},
                "pages": {"type": "string", "description": "comma separated 1-based pages, e.g. '1,3,5'"},
                "out_dir": {"type": "string", "description": "output directory (default ./renders)"},
                "tag": {"type": "string", "description": "filename prefix (default 'page')"},
                "dpi": {"type": "integer", "description": "render DPI (default 110)"},
                "clip": {"type": "string", "description": "x0,y0,x1,y1 fractions of page rect (top-left origin)"},
                "outline_only": {"type": "boolean", "description": "only list page text outlines"},
            },
            "required": ["pdf"],
        },
    },
    {
        "name": "gssap_parse",
        "description": "Parse 广厦 GSSAP fixed-width GBK text output (结构信息/位移/周期/水平力/内外力等) "
                       "into structured JSON items: headings, paragraphs, key-value pairs, tables "
                       "(merged headers, total rows), modal summaries.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "path to GSSAP .txt output (GBK)"},
                "encoding": {"type": "string", "description": "text encoding, default gbk"},
                "keep_modesum": {"type": "boolean", "description": "keep per-mode modal blocks (default false)"},
            },
            "required": ["path"],
        },
    },
    {
        "name": "docx_review",
        "description": "Extract review comments (paragraphs in order, with inline image references) and "
                       "tables from a .docx; optionally dump embedded images to <out_dir>/img.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "docx": {"type": "string"},
                "out_dir": {"type": "string", "description": "directory to dump images (optional)"},
            },
            "required": ["docx"],
        },
    },
    {
        "name": "uia_agent",
        "description": "Optional Windows adapter: send a command to the elevated UI automation agent "
                       "(adapters/uia_agent). Ops: ping, windows, screenshot, click, drag, key, type, "
                       "paste, focus, spawn, kill, run, procs, sleep. Requires the agent to be running.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "op": {"type": "string"},
                "url": {"type": "string", "description": "agent URL, default http://127.0.0.1:8765"},
            },
            "required": ["op"],
        },
    },
    {
        "name": "gscad_compute",
        "description": "Optional Windows adapter: run the headless GSCAD pipeline "
                       "(sscad64 preprocess -> NSSlab64 -> GSSAP) for a .prj project, collect metrics and "
                       "write run_manifest.json proving BOTH the model (.prj/.gsp rebuilt with GsGen after "
                       "since, with a new gsgen_*.cmd) and the GSSAP outputs are fresh. Pass since recorded "
                       "BEFORE modeling; otherwise the model check fails. Requires GSCAD installed and the "
                       "elevated UI agent running.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prj": {"type": "string", "description": "full path to the GSCAD .prj file"},
                "timeout": {"type": "integer", "description": "seconds, default 300"},
                "manifest_out": {"type": "string", "description": "manifest path (default next to .prj)"},
                "since": {"type": "string", "description": "modeling start time recorded BEFORE GsGen modeling "
                                                            "(epoch seconds or YYYY-MM-DD[THH:MM:SS]); default now"},
            },
            "required": ["prj"],
        },
    },
    {
        "name": "provenance_manifest",
        "description": "Create run_manifest.json for a GSCAD project: hashes model files (.prj/.gsp/"
                       "gsgen_*.cmd) and 9 core GSSAP outputs, verifies outputs exist/non-empty/modified "
                       "after since AND that the model was rebuilt after since (.prj/.gsp fresh + a new "
                       "gsgen_*.cmd). fresh_ok is false for old models reused with a new compute.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prj": {"type": "string", "description": "path to the GSCAD .prj file"},
                "since": {"type": "string", "description": "modeling start time recorded BEFORE GsGen modeling "
                                                            "(epoch seconds or YYYY-MM-DD[THH:MM:SS])"},
                "out": {"type": "string", "description": "manifest path (default next to .prj)"},
                "note": {"type": "string"},
            },
            "required": ["prj"],
        },
    },
    {
        "name": "provenance_verify",
        "description": "Verify a run_manifest.json: GSSAP outputs still exist, hashes unchanged, mtime >= "
                       "since; model .prj/.gsp rebuilt after since with a new gsgen_*.cmd and unchanged "
                       "hashes. Used by the QA gate to reject stale outputs or a reused old model.",
        "inputSchema": {
            "type": "object",
            "properties": {"manifest": {"type": "string", "description": "path to run_manifest.json"}},
            "required": ["manifest"],
        },
    },
    {
        "name": "deliverable_score",
        "description": "Objective deterministic scoring (0-100, grade A/B/C/D) of a deliverables directory "
                       "(01_*.zip + 02..06_*.pdf, optional run_manifest.json): completeness, layout QA, "
                       "drawing-sheet checks, provenance manifest, content keywords and file structure. "
                       "No LLM or subjective judgement; same files always give the same score.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dir": {"type": "string", "description": "directory with deliverables (or its out/ subdir)"},
                "spec": {"type": "object", "description": "optional score spec overrides (min_pages, required_text, fill_low...)"},
                "manifest": {"type": "string", "description": "optional run_manifest.json path"},
                "min_score": {"type": "number", "description": "pass threshold, default 60"},
            },
            "required": ["dir"],
        },
    },
    {
        "name": "deliverable_supervise",
        "description": "Supervise a deliverables directory (read-only): file specs (presence, naming, "
                       "readability, zip integrity), layout/sheet audit, integrity scan (placeholder / "
                       "failure tokens such as TODO, 待补充, 占位, nan, #REF! plus key-number trace against "
                       "GSSAP metrics), provenance verification (run_manifest.json) and objective score. "
                       "Returns per-check status pass/warn/fail/skip with details.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "dir": {"type": "string", "description": "directory with deliverables (or its out/ subdir)"},
                "spec": {"type": "string", "description": "optional path to qa_spec.json (thresholds, per-file checks, provenance)"},
                "base": {"type": "string", "description": "base directory for relative paths in spec"},
                "manifest": {"type": "string", "description": "optional run_manifest.json path"},
                "metrics": {"type": "object", "description": "optional metrics dict for the number trace"},
                "sources": {"type": "array", "items": {"type": "string"},
                            "description": "optional files/dirs used as the source corpus for the number trace"},
                "strict": {"type": "boolean", "description": "strict layout thresholds (default true)"},
                "min_score": {"type": "number", "description": "score threshold, default 60"},
            },
            "required": ["dir"],
        },
    },
]


# ---------------------------------------------------------------------------
# tool implementations
# ---------------------------------------------------------------------------
def _tool_pdf_audit(args):
    pdf = args["pdf"]
    ign = args.get("ignore_low_pages")
    ign_pages = tuple(int(x) for x in str(ign).split(",") if x.strip()) if ign is not None else (1,)
    res = _audit.audit_all(pdf, toc_pages=args.get("toc_pages"), fill_low=float(args.get("fill_low", 0.55)),
                           ignore_low_pages=ign_pages, text_low_min=int(args.get("text_low_min", 60)))
    return res


def _tool_pdf_render(args):
    pdf = args["pdf"]
    if args.get("outline_only"):
        return {"pdf": pdf, "outline": _render.outline(pdf)}
    pages = None
    if args.get("pages"):
        pages = [int(x) for x in str(args["pages"]).split(",") if x.strip()]
    clip = None
    if args.get("clip"):
        clip = tuple(float(x) for x in str(args["clip"]).split(","))
    paths = _render.render_pages(pdf, pages=pages, out_dir=args.get("out_dir", "renders"),
                                 tag=args.get("tag", "page"), dpi=int(args.get("dpi", 110)), clip=clip)
    return {"pdf": pdf, "files": paths}


def _tool_gssap_parse(args):
    path = args["path"]
    enc = args.get("encoding", "gbk")
    with open(path, "rb") as f:
        raw = f.read()
    try:
        txt = raw.decode(enc, "replace")
    except LookupError:
        txt = raw.decode("gbk", "replace")
    items = _gssap.parse_gssap(txt)
    if not args.get("keep_modesum"):
        items = _gssap.drop_modesum(items)
    out = _gssap.items_to_json(items)
    counts = {}
    for it in out:
        counts[it["type"]] = counts.get(it["type"], 0) + 1
    return {"path": path, "counts": counts, "items": out}


def _tool_docx_review(args):
    from . import docx_review as _dr
    res = _dr.extract(args["docx"], out_dir=args.get("out_dir"))
    return res


def _agent_url(args):
    return str(args.get("url") or os.environ.get("STRUCTCAD_UIA_URL") or "http://127.0.0.1:8765").rstrip("/")


def _tool_uia_agent(args):
    kw = dict(args)
    kw.pop("url", None)
    url = _agent_url(args)
    if kw.get("op") == "ping":
        with urllib.request.urlopen(url + "/ping", timeout=5) as r:
            return json.loads(r.read().decode("utf-8"))
    req = urllib.request.Request(url + "/cmd", data=json.dumps(kw).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            res = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        raise RuntimeError("uia agent unavailable: %s (start it with adapters/uia_agent/ensure_agent.ps1)" % e)
    if not res.get("ok"):
        raise RuntimeError(res.get("error") + "\n" + res.get("trace", ""))
    return res["result"]


def _tool_gscad_compute(args):
    import time as _time
    from . import provenance as _prov
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    adapter = os.path.join(root, "adapters", "gscad")
    if adapter not in sys.path:
        sys.path.insert(0, adapter)
    try:
        import compute  # adapters/gscad/compute.py
    except Exception as e:
        raise RuntimeError("gscad adapter not importable: %s" % e)
    since = _prov.parse_since(args.get("since")) if args.get("since") not in (None, "") else _time.time()
    res = compute.run_gssap(args["prj"], timeout=int(args.get("timeout", 300)))
    man = _prov.create_manifest(args["prj"], since=since, out_path=args.get("manifest_out"),
                                metrics=res.get("metrics"),
                                note="gscad_compute ok=%s elapsed=%s" % (res.get("ok"), res.get("elapsed")))
    return {"ok": res.get("ok") and man["fresh_ok"], "prj": res.get("prj"), "steps": res.get("steps"),
            "elapsed": res.get("elapsed"), "files": res.get("files"),
            "metrics": res.get("metrics"), "errors": res.get("errors"),
            "fresh_ok": man["fresh_ok"], "outputs_ok": man["outputs_ok"], "model_ok": man["model_ok"],
            "model": man["model"], "manifest": man["manifest_path"]}


def _tool_provenance_manifest(args):
    from . import provenance as _prov
    man = _prov.create_manifest(args["prj"], since=args.get("since"), out_path=args.get("out"),
                                note=args.get("note", ""))
    return {k: v for k, v in man.items() if k not in ("outputs", "model_files")} | {
        "outputs": [{"name": o["name"], "exists": o.get("exists"), "size": o.get("size"),
                     "mtime_iso": o.get("mtime_iso"), "fresh": o.get("fresh")} for o in man["outputs"]],
        "model_files": [{"name": m["name"], "size": m["size"], "mtime_iso": m["mtime_iso"],
                         "fresh": m["fresh"]} for m in man["model_files"]]}


def _tool_provenance_verify(args):
    from . import provenance as _prov
    return _prov.verify_manifest(args["manifest"])


def _tool_deliverable_score(args):
    from . import score as _score
    return _score.score_dir(args["dir"], spec=args.get("spec"), manifest=args.get("manifest"),
                            min_pass=float(args.get("min_score", 60)))


def _tool_deliverable_supervise(args):
    from . import supervise as _sup
    spec = None
    if args.get("spec"):
        with open(args["spec"], "r", encoding="utf-8") as f:
            spec = json.load(f)
    if args.get("base"):
        base = args["base"]
    elif args.get("spec"):
        base = os.path.dirname(os.path.abspath(args["spec"]))
    else:
        base = args["dir"]
    return _sup.supervise(args["dir"], spec=spec, base_dir=base, manifest=args.get("manifest"),
                          metrics=args.get("metrics"), min_score=float(args.get("min_score", 60)),
                          sources=args.get("sources"), strict=bool(args.get("strict", True)))


HANDLERS = {
    "pdf_audit": _tool_pdf_audit,
    "pdf_render": _tool_pdf_render,
    "gssap_parse": _tool_gssap_parse,
    "docx_review": _tool_docx_review,
    "uia_agent": _tool_uia_agent,
    "gscad_compute": _tool_gscad_compute,
    "provenance_manifest": _tool_provenance_manifest,
    "provenance_verify": _tool_provenance_verify,
    "deliverable_score": _tool_deliverable_score,
    "deliverable_supervise": _tool_deliverable_supervise,
}


# ---------------------------------------------------------------------------
# JSON-RPC plumbing
# ---------------------------------------------------------------------------
def _reply(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _result(mid, result):
    _reply({"jsonrpc": "2.0", "id": mid, "result": result})


def _error(mid, code, message):
    _reply({"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}})


def handle_message(msg):
    """handle one JSON-RPC message; returns response dict or None for notifications."""
    if not isinstance(msg, dict):
        return {"jsonrpc": "2.0", "id": None, "error": {"code": -32600, "message": "invalid request"}}
    mid = msg.get("id")
    method = msg.get("method")
    params = msg.get("params") or {}
    if method is None:
        return None
    if method == "initialize":
        ver = params.get("protocolVersion") or PROTOCOL_VERSION
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": ver,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": __version__},
        }}
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        fn = HANDLERS.get(name)
        if fn is None:
            return {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": "unknown tool: %s" % name}], "isError": True}}
        try:
            out = fn(args)
            text = json.dumps(out, ensure_ascii=False)
            return {"jsonrpc": "2.0", "id": mid, "result": {"content": [{"type": "text", "text": text}], "isError": False}}
        except Exception as e:
            return {"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": "ERROR: %s" % e}], "isError": True}}
    if mid is None:
        return None
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not found: %s" % method}}


def serve(stdin=None, stdout=None):
    """stdio loop (newline-delimited JSON-RPC 2.0)."""
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception:
            stdout.write(json.dumps({"jsonrpc": "2.0", "id": None,
                                     "error": {"code": -32700, "message": "parse error"}}) + "\n")
            stdout.flush()
            continue
        msgs = msg if isinstance(msg, list) else [msg]
        for m in msgs:
            resp = handle_message(m)
            if resp is not None:
                stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                stdout.flush()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    serve()


if __name__ == "__main__":
    main()
