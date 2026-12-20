# -*- coding: utf-8 -*-
"""Numeric consistency and traceability checks for generated documents (read-only).

Three checks against the GSSAP metrics and a source corpus (GSSAP outputs, data JSON):

  * facts      key metrics recorded by GSSAP (T1, total weight, period ratio, total floors,
               drift angles) quoted in the document must equal the recorded values - a
               different number next to the same label is reported as a mismatch
  * conflicts  the same metric must not be quoted with different values in different places
  * sources    numbers with engineering units (and 1/N drift ratios) in the document should
               be traceable to the source corpus; numbers that appear nowhere are listed as
               "unsourced" (possible fabricated data)

The module only reports findings; it does not modify documents.
"""
import os
import re

# ---- numeric claim extraction -------------------------------------------------------------
UNITS = r"(?:kN·m|kN/m²|kN/m2|kN/m|kN|N/mm²|N/mm2|MPa|kPa|mm²|mm2|mm|m³|m3|m²|m2|m|s|%)"
NUM_RE = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")
CLAIM_RE = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)\s*(" + UNITS + r")(?![\w])")
RATIO_RE = re.compile(r"(?<![\w.])1/(\d{2,4})(?![\d.])")

# words that mark a number as a code limit / requirement rather than a result
LIMIT_WORDS = ("限值", "≤", "<=", "小于", "不应", "不超过", "不宜", "超过", "允许", "规范", "要求")

# key -> (label, patterns, kind, abs_tol)
FACT_SPECS = (
    ("T1_s", "第一周期 T1",
     (r"第一周期\s*(?:T1)?\s*[=＝:：]?\s*([0-9]+(?:\.[0-9]+)?)\s*s",
      r"(?<![A-Za-z0-9])T1\s*[=＝:：]\s*([0-9]+(?:\.[0-9]+)?)\s*s"), "float", 0.06),
    ("total_weight_kn", "总重力荷载代表值",
     (r"(?:总重力荷载代表值|结构总重力|总重力)[^0-9]{0,14}([0-9][0-9,\.]*)\s*kN",), "float", 0.01),
    ("torsion_to_translation_ratio", "周期比 Tt/T1",
     (r"周期比\s*(?:Tt\s*/\s*T1)?\s*[^0-9]{0,8}([0-9]+(?:\.[0-9]+)?)",), "float", 0.02),
    ("total_floors", "结构总层数",
     (r"(?:共|总计|总层数[^0-9]{0,4})\s*(\d+)\s*(?:个)?(?:自然)?层",), "int", 0),
    ("seismic_max_interstory_drift_angle", "地震最大层间位移角",
     (r"(?:地震|多遇地震)[^。；]{0,40}?层间位移角[^0-9]{0,14}1/(\d+)",), "ratio", 0),
    ("wind_max_interstory_drift_angle", "风荷载最大层间位移角",
     (r"风荷载[^。；]{0,24}?1/(\d+)",), "ratio", 0),
)


def _is_limit_context(txt, m):
    ctx = txt[max(0, m.start() - 10):m.end() + 6]
    return any(w in ctx for w in LIMIT_WORDS)


def _iter_metric_matches(pages, specs=FACT_SPECS):
    """yield (key, label, kind, tol, page_no, value, context) for every metric occurrence."""
    for key, label, pats, kind, tol in specs:
        for pno, txt in enumerate(pages, 1):
            for pat in pats:
                for m in re.finditer(pat, txt):
                    if _is_limit_context(txt, m):
                        continue
                    raw = m.group(1).replace(",", "")
                    try:
                        v = float(raw)
                    except ValueError:
                        continue
                    ctx = re.sub(r"\s+", " ", txt[max(0, m.start() - 14):m.end() + 16]).strip()
                    yield key, label, kind, tol, pno, v, ctx


def check_facts(pages, metrics, specs=FACT_SPECS):
    """quoted metric values must match the recorded GSSAP metrics (mismatches are returned)."""
    summary = metrics.get("summary") if isinstance(metrics, dict) and isinstance(metrics.get("summary"), dict) else (metrics or {})
    expected = {}
    for key, label, _pats, kind, _tol in specs:
        v = summary.get(key)
        if v in (None, ""):
            continue
        if kind == "ratio":
            m = re.search(r"1/(\d+)", str(v))
            if not m:
                continue
            expected[key] = float(m.group(1))
        else:
            try:
                expected[key] = float(v)
            except (TypeError, ValueError):
                continue
    found = {}
    for key, label, kind, tol, pno, v, ctx in _iter_metric_matches(pages, specs):
        found.setdefault(key, []).append((pno, v, ctx))
    results = []
    for key, label, _pats, kind, tol in specs:
        if key not in expected:
            continue
        expv = expected[key]
        occ = found.get(key, [])
        bad = []
        for pno, v, ctx in occ:
            if kind == "int":
                ok = abs(v - expv) < 0.5
            else:
                ok = abs(v - expv) <= max(tol, abs(expv) * 0.01)
            if not ok:
                bad.append({"page": pno, "found": v, "expected": round(expv, 4) if kind != "int" else int(expv),
                            "context": ctx[:70]})
        results.append({"key": key, "label": label, "expected": summary.get(key),
                        "occurrences": len(occ), "mismatches": bad})
    return {"ok": all(not r["mismatches"] for r in results), "facts": results}


def check_conflicts(pages, specs=FACT_SPECS):
    """the same metric quoted with different values in different places -> conflict."""
    vals = {}
    for key, label, kind, tol, pno, v, ctx in _iter_metric_matches(pages, specs):
        vals.setdefault(key, {"label": label, "kind": kind, "tol": tol, "items": []})
        vals[key]["items"].append((pno, v))
    conflicts = []
    for key, ent in vals.items():
        items = ent["items"]
        if len(items) < 2:
            continue
        base = items[0][1]
        conflict = False
        for pno, v in items[1:]:
            if ent["kind"] == "int":
                if abs(v - base) >= 0.5:
                    conflict = True
                    break
            elif abs(v - base) > max(ent["tol"], abs(base) * 0.01):
                conflict = True
                break
        if conflict:
            conflicts.append({"key": key, "label": ent["label"],
                              "values": sorted(set(round(x[1], 3) for x in items)),
                              "pages": sorted(set(x[0] for x in items))})
    return {"ok": not conflicts, "conflicts": conflicts}


# ---- source corpus traceability -----------------------------------------------------------
def load_corpus(paths, max_file_mb=3.0, skip_names=("plan_raw.json", "geology_raw.json")):
    """load text from files / directories (txt, json, csv, md) into one corpus string.

    Large files (> max_file_mb) and raw drawing dumps are skipped: they contain millions of
    coordinates that would make almost any number look "sourced".
    """
    if isinstance(paths, str):
        paths = [paths]
    limit = max_file_mb * 1024 * 1024
    files = []
    for p in paths or []:
        if not p:
            continue
        if os.path.isdir(p):
            for root, _dirs, names in os.walk(p):
                for n in sorted(names):
                    if n.lower().endswith(("_raw.json",)) or n in skip_names:
                        continue
                    if n.lower().endswith((".txt", ".json", ".csv", ".md")):
                        fp = os.path.join(root, n)
                        try:
                            if os.path.getsize(fp) <= limit:
                                files.append(fp)
                        except OSError:
                            pass
        elif os.path.isfile(p):
            files.append(p)
    texts = []
    used = []
    for fp in files:
        try:
            if os.path.getsize(fp) > limit:
                continue
            with open(fp, "rb") as fh:
                raw = fh.read()
        except OSError:
            continue
        for enc in ("utf-8", "gbk", "latin-1"):
            try:
                texts.append(raw.decode(enc))
                used.append(fp)
                break
            except UnicodeDecodeError:
                continue
    return {"text": "\n".join(texts), "files": used, "chars": sum(len(t) for t in texts)}


def _number_index(corpus_text):
    nums = sorted(set(float(x.replace(",", "")) for x in NUM_RE.findall(corpus_text)))
    norm = re.sub(r"[\s,，]", "", corpus_text)
    return nums, norm


def _has_close(nums, v, tol):
    import bisect
    i = bisect.bisect_left(nums, v - tol)
    return i < len(nums) and nums[i] <= v + tol


def check_sources(pages, corpus_text, allow_patterns=None, max_report=40, index=None):
    """list numeric claims with units (and 1/N ratios) that do not occur in the source corpus.

    ``index`` is an optional prebuilt ``_number_index(corpus_text)`` result, so several
    documents can be checked against the same corpus without re-indexing it each time.
    """
    nums, norm = index if index is not None else _number_index(corpus_text)
    allow = []
    for p in (allow_patterns or []):
        try:
            allow.append(re.compile(p, re.I))
        except re.error:
            pass

    def allowed(ctx):
        return any(a.search(ctx) for a in allow)

    total = 0
    unsourced = []
    for pno, txt in enumerate(pages, 1):
        for m in CLAIM_RE.finditer(txt):
            total += 1
            raw = m.group(1)
            unit = m.group(2)
            v = float(raw)
            ctx = re.sub(r"\s+", " ", txt[max(0, m.start() - 24):m.end() + 10]).strip()
            if allowed(ctx) or _is_limit_context(txt, m):
                continue
            dec = len(raw.split(".")[1]) if "." in raw else 0
            tol = 0.5 * (10 ** -dec) + 1e-9
            if _has_close(nums, v, tol):
                continue
            if abs(v) >= 1000 and _has_close(nums, v, abs(v) * 0.005):
                continue
            unsourced.append({"page": pno, "value": raw, "unit": unit, "context": ctx[:70]})
        for m in RATIO_RE.finditer(txt):
            total += 1
            if ("1/" + m.group(1)) in norm:
                continue
            ctx = re.sub(r"\s+", " ", txt[max(0, m.start() - 24):m.end() + 10]).strip()
            if allowed(ctx) or _is_limit_context(txt, m):
                continue
            unsourced.append({"page": pno, "value": "1/" + m.group(1), "unit": "", "context": ctx[:70]})
    return {"ok": not unsourced, "total": total, "count": len(unsourced),
            "ratio": round(len(unsourced) / float(total), 3) if total else 0.0,
            "unsourced": unsourced[:max_report]}
