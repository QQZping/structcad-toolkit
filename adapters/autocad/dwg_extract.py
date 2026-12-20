# -*- coding: utf-8 -*-
"""Extract plan data from DWG/DXF using the locally installed AutoCAD + ezdxf.

Only AutoCAD (one of the three base applications) and ``ezdxf`` (``pip install -e .[cad]``)
are required:

  DWG --(AutoCAD accoreconsole, headless)--> DXF --(ezdxf)--> plan_raw.json

The JSON keeps a generic, layer-preserving dump (texts / lines / polylines / circles /
inserts) so an AI agent can map layers to axes, walls, beams, slabs, rooms and build
``project.json`` following workflow/01_modeling.md.

Usage:
    python dwg_extract.py <input.dwg|input.dxf> [--out plan_raw.json] [--dxf out.dxf]
                          [--acad-home "C:\\Program Files\\Autodesk\\AutoCAD 2020"]
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile


def find_accoreconsole(acad_home=None):
    cands = []
    if acad_home:
        cands.append(os.path.join(acad_home, "accoreconsole.exe"))
    env = os.environ.get("AUTOCAD_HOME")
    if env:
        cands.append(os.path.join(env, "accoreconsole.exe"))
    for base in (r"C:\Program Files\Autodesk", r"C:\Program Files (x86)\Autodesk"):
        cands += sorted(glob.glob(os.path.join(base, "AutoCAD *", "accoreconsole.exe")), reverse=True)
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def dwg_to_dxf(dwg, dxf=None, acad_home=None, timeout=180):
    """headless DWG -> DXF through AutoCAD's accoreconsole; returns dxf path."""
    dwg = os.path.abspath(dwg)
    if not os.path.isfile(dwg):
        raise FileNotFoundError(dwg)
    exe = find_accoreconsole(acad_home)
    if not exe:
        raise RuntimeError("accoreconsole.exe not found; install AutoCAD or pass --acad-home")
    if dxf is None:
        dxf = os.path.splitext(dwg)[0] + ".dxf"
    dxf = os.path.abspath(dxf)
    os.makedirs(os.path.dirname(dxf), exist_ok=True)
    if os.path.isfile(dxf):
        os.remove(dxf)
    fd, scr = tempfile.mkstemp(suffix=".scr", text=True)
    os.close(fd)
    with open(scr, "w", encoding="ascii", errors="replace") as f:
        f.write("_.DXFOUT\n\"%s\"\n16\n_.QUIT\n" % dxf)
    try:
        p = subprocess.run([exe, "/i", dwg, "/s", scr, "/l", "en-US"], capture_output=True, timeout=timeout)
    finally:
        try:
            os.remove(scr)
        except OSError:
            pass
    if not os.path.isfile(dxf) or os.path.getsize(dxf) <= 0:
        tail = ((p.stdout or b"") + (p.stderr or b"")).decode("gbk", "replace")[-400:]
        raise RuntimeError("DXFOUT failed (rc=%s): %s" % (p.returncode, tail))
    return dxf


def extract_dxf(dxf_path, max_entities=200000):
    """generic layer-preserving entity dump (coordinates in drawing units, usually mm)."""
    import ezdxf
    doc = ezdxf.readfile(dxf_path)
    msp = doc.modelspace()
    out = {"source": os.path.abspath(dxf_path), "layers": [l.dxf.name for l in doc.layers],
           "counts": {}, "texts": [], "lines": [], "polylines": [], "circles": [], "inserts": []}
    n = 0
    for e in msp:
        n += 1
        if n > max_entities:
            break
        t = e.dxftype()
        layer = getattr(e.dxf, "layer", "0")
        out["counts"].setdefault(layer, {})
        out["counts"][layer][t] = out["counts"][layer].get(t, 0) + 1
        try:
            if t in ("TEXT", "MTEXT"):
                txt = e.plain_text() if t == "MTEXT" else e.dxf.text
                ins = e.dxf.insert
                out["texts"].append({"layer": layer, "text": txt.strip(), "x": round(ins.x, 1), "y": round(ins.y, 1),
                                     "height": round(float(getattr(e.dxf, "height", 0) or 0), 1),
                                     "rotation": round(float(getattr(e.dxf, "rotation", 0) or 0), 1)})
            elif t == "LINE":
                s, en = e.dxf.start, e.dxf.end
                out["lines"].append({"layer": layer, "x1": round(s.x, 1), "y1": round(s.y, 1),
                                     "x2": round(en.x, 1), "y2": round(en.y, 1)})
            elif t in ("LWPOLYLINE", "POLYLINE"):
                pts = [(round(p[0], 1), round(p[1], 1)) for p in e.get_points("xy")] if t == "LWPOLYLINE" \
                    else [(round(v.dxf.location.x, 1), round(v.dxf.location.y, 1)) for v in e.vertices]
                out["polylines"].append({"layer": layer, "closed": bool(e.closed), "points": pts})
            elif t == "CIRCLE":
                c = e.dxf.center
                out["circles"].append({"layer": layer, "x": round(c.x, 1), "y": round(c.y, 1),
                                       "r": round(e.dxf.radius, 1)})
            elif t == "INSERT":
                ins = e.dxf.insert
                attribs = {}
                try:
                    for a in e.attribs:
                        tag = getattr(a.dxf, "tag", None)
                        if tag:
                            attribs[tag] = getattr(a.dxf, "text", "")
                except Exception:
                    pass
                out["inserts"].append({"layer": layer, "name": e.dxf.name, "x": round(ins.x, 1), "y": round(ins.y, 1),
                                       "attribs": attribs})
        except Exception:
            continue
    return out


def extract(path, out_json=None, dxf=None, acad_home=None):
    src = os.path.abspath(path)
    if src.lower().endswith(".dwg"):
        dxf_path = dwg_to_dxf(src, dxf=dxf, acad_home=acad_home)
    else:
        dxf_path = src
    data = extract_dxf(dxf_path)
    data["original"] = src
    if out_json:
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        data["out"] = os.path.abspath(out_json)
    return data


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", default="plan_raw.json")
    ap.add_argument("--dxf", default=None)
    ap.add_argument("--acad-home", default=None)
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args(argv)
    try:
        d = extract(a.input, out_json=a.out, dxf=a.dxf, acad_home=a.acad_home)
    except Exception as e:
        print("ERROR:", e, file=sys.stderr)
        return 1
    print("written", d["out"])
    print("layers", len(d["layers"]), "texts", len(d["texts"]), "lines", len(d["lines"]),
          "polylines", len(d["polylines"]), "circles", len(d["circles"]), "inserts", len(d["inserts"]))
    if a.summary:
        for layer, cnt in sorted(d["counts"].items()):
            print("  layer %-24s %s" % (layer, cnt))
        for t in d["texts"][:20]:
            print("  text  %-16s %r @(%.0f,%.0f)" % (t["layer"], t["text"][:30], t["x"], t["y"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
