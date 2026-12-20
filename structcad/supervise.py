# -*- coding: utf-8 -*-
"""Deliverable supervision ("监理"): read-only checks on a generated deliverables directory.

This module reports facts; it does not generate, edit or prescribe anything.  Feed it a
directory containing ``01_*.zip`` + ``02..06_*.pdf`` (optionally a ``qa_spec.json`` and a
``run_manifest.json``) and it checks, one item at a time:

  files        expected deliverables exist, non-empty, named ``0X_*``, readable (PDF / ZIP)
  layout       text overlap, off-page text, blank / low-text / low-fill pages, kinsoku
               punctuation, TOC printed-page mismatches, optional drawing-sheet checks
  collision    text colliding with stroked lines / dark fills / images, and tight
               text-text overlaps (text misplacement / text over graphics)
  integrity    placeholder / failure tokens (TODO, 待补充, 占位, ???, nan, #REF! ...) in the
               PDFs and the ZIP README, plus a trace of key numbers quoted in the calculation
               book against the recorded GSSAP metrics
  data         facts (quoted metric values must equal the GSSAP metrics), conflicts (same
               metric quoted with different values) and source trace (numbers with units that
               do not occur in the GSSAP outputs / data JSON -> possible fabricated data)
  provenance   run_manifest.json: model rebuilt and outputs regenerated after ``since``,
               hashes unchanged (see structcad.provenance)
  score        objective 0-100 score (see structcad.score)

By default the supervisor is strict: fill ratio 0.55, only cover/TOC pages exempt, zero
tolerance for collisions.  Override via ``spec["supervise"]`` or ``strict=False``.

Every check carries a status: ``pass`` / ``warn`` / ``fail`` / ``skip``.  ``ok`` is True when
no check has status ``fail``.  Thresholds come from the qa spec when given (otherwise the
same defaults as :mod:`structcad.qa`).
"""
import json
import os
import re
import zipfile

from ._fitz import fitz
from . import audit as _audit
from . import data_audit as _data
from . import provenance as _prov
from . import qa as _qa
from . import score as _score

SCHEMA = "structcad-supervise/1"
DELIVERABLES = ("01", "02", "03", "04", "05", "06")
PDF_KEYS = ("02", "03", "04", "05", "06")
EXT = {"01": ".zip", "02": ".pdf", "03": ".pdf", "04": ".pdf", "05": ".pdf", "06": ".pdf"}
LABELS = {
    "01": "01 计算模型备份 ZIP", "02": "02 计算书 PDF", "03": "03 基础计算书 PDF",
    "04": "04 施工图 PDF", "05": "05 深化设计图 PDF", "06": "06 思考题解答 PDF",
}

# token -> (label, regex).  These are signals of unfinished / failed content, not style rules.
PLACEHOLDER_RULES = (
    ("nan", "数值失败标记 NaN", r"-?nan\(ind\)|(?<![A-Za-z0-9_])nan(?![A-Za-z0-9_])"),
    ("excel_error", "Excel 错误值", r"#(?:DIV/0!|REF!|VALUE!|NAME\?|N/A)"),
    ("todo", "未完成标记", r"\b(?:TODO|TBD|FIXME)\b"),
    ("pending", "待补充文字", r"待补充|待完善|待填写|待确认|待核实|待定"),
    ("placeholder", "占位文字", r"占位|示例文字|示例内容|lorem ipsum"),
    ("ellipsis", "省略内容", r"此处省略|以下省略|略去"),
    ("xxx", "占位符", r"XXX+|ＸＸＸ+|\?\?\?+|？？？+"),
)

# strict defaults used by the supervisor (independent of lax qa_spec thresholds)
STRICT = {"fill_low": 0.55, "ignore_low_pages": (1, 2), "text_low_min": 60, "collision_max": 0}

# key metrics quoted in the calculation book should be traceable to the GSSAP metrics
TRACE_KEYS = (
    ("total_floors", "总层数", "%.0f"),
    ("total_weight_kn", "总重力荷载代表值", "%.0f"),
    ("T1_s", "第一周期 T1", "%.2f"),
    ("torsion_to_translation_ratio", "周期比 Tt/T1", "%.2f"),
)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def _key_of(filename):
    """map '02_计算书.pdf' -> '02' (deliverable prefix); None when not a deliverable name."""
    m = re.match(r"^(\d{2})[_\-\s.]", filename) or re.match(r"^(\d{2})", filename)
    if not m:
        return None
    k = m.group(1)
    if k not in EXT or not filename.lower().endswith(EXT[k]):
        return None
    return k


def _pdf_text_pages(pdf):
    doc = fitz.open(pdf)
    try:
        return [pg.get_text() for pg in doc]
    finally:
        doc.close()


def scan_text(text, allow=None):
    """find placeholder / failure tokens in a text blob; returns a list of hit dicts.

    ``allow`` is an optional list of regexes; a hit is skipped when its surrounding
    snippet matches one of them (use it to whitelist legitimate occurrences).
    """
    hits = []
    if not text:
        return hits
    allow_res = []
    for p in (allow or []):
        try:
            allow_res.append(re.compile(p, re.I))
        except re.error:
            pass
    for rid, label, pat in PLACEHOLDER_RULES:
        for m in re.finditer(pat, text, flags=re.I):
            s, e = m.start(), m.end()
            snippet = re.sub(r"\s+", " ", text[max(0, s - 18):min(len(text), e + 18)]).strip()
            if any(r.search(snippet) for r in allow_res):
                continue
            hits.append({"rule": rid, "label": label, "text": m.group(0), "snippet": snippet})
    return hits


def _trace_values(text, metrics):
    """check that key metrics recorded by GSSAP appear in the text; returns missing ones."""
    if not text or not metrics:
        return []
    summary = metrics.get("summary") if isinstance(metrics.get("summary"), dict) else metrics
    norm = re.sub(r"[\s,，]", "", text)
    out = []
    for key, label, fmt in TRACE_KEYS:
        v = summary.get(key)
        if v is None:
            continue
        try:
            f = float(v)
        except (TypeError, ValueError):
            continue
        cands = {fmt % f, "%.2f" % f, "%.1f" % f, "%.0f" % f, "%d" % round(f)}
        if not any(c in norm for c in cands):
            out.append({"key": key, "label": label, "value": v,
                        "detail": "%s=%s 未在计算书正文中出现（可能被改写或未引用本次结果）" % (label, v)})
    return out


def _discover(directory, spec, base_dir):
    """locate deliverables: explicit spec paths first, then scan directory and directory/out."""
    found = {}
    for it in ((spec or {}).get("files") or []):
        if not isinstance(it, dict):
            continue
        p = it.get("path") or it.get("name")
        if not p:
            continue
        ap = p if os.path.isabs(p) else os.path.join(base_dir, p)
        k = _key_of(os.path.basename(ap))
        if k and k not in found and os.path.isfile(ap):
            found[k] = {"path": os.path.abspath(ap), "item": it, "source": "spec"}
    for d in (directory, os.path.join(directory, "out")):
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d)):
            k = _key_of(fn)
            if not k or k in found:
                continue
            ap = os.path.join(d, fn)
            if os.path.isfile(ap):
                found[k] = {"path": os.path.abspath(ap), "item": None, "source": "scan"}
    return found


def _find_manifest(directory, spec, base_dir, manifest):
    cands = []
    if manifest:
        cands.append(manifest if os.path.isabs(manifest) else os.path.join(base_dir, manifest))
    prov = (spec or {}).get("provenance")
    mp = prov.get("manifest") if isinstance(prov, dict) else prov
    if mp:
        cands.append(mp if os.path.isabs(mp) else os.path.join(base_dir, mp))
    cands += [os.path.join(directory, "run_manifest.json"),
              os.path.join(directory, "out", "run_manifest.json"),
              os.path.join(os.path.dirname(directory), "run_manifest.json")]
    for c in cands:
        if c and os.path.isfile(c):
            return os.path.abspath(c)
    return None


# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------
def _check_files(found):
    details = []
    missing = []
    broken = 0
    warn = 0
    for k in DELIVERABLES:
        ent = found.get(k)
        if not ent:
            missing.append(k)
            details.append("缺失 %s（应命名为 %s_*.%s）" % (LABELS[k], k, EXT[k].lstrip(".")))
            continue
        p = ent["path"]
        fn = os.path.basename(p)
        if not fn.startswith(k + "_"):
            warn += 1
            details.append("命名不符合 %s_* 约定: %s" % (k, fn))
        try:
            size = os.path.getsize(p)
        except OSError as e:
            broken += 1
            details.append("无法读取 %s: %s" % (fn, e))
            continue
        if size <= 0:
            broken += 1
            details.append("空文件: %s" % fn)
            continue
        if k == "01":
            try:
                with zipfile.ZipFile(p) as z:
                    names = [n.lower() for n in z.namelist()]
                    if z.testzip() is not None:
                        broken += 1
                        details.append("zip 校验失败: %s" % fn)
                    if not any("readme" in n for n in names):
                        warn += 1
                        details.append("zip 缺少 README: %s" % fn)
            except Exception as e:
                broken += 1
                details.append("zip 无法读取: %s (%s)" % (fn, e))
        else:
            try:
                doc = fitz.open(p)
                n = doc.page_count
                doc.close()
                if n <= 0:
                    broken += 1
                    details.append("PDF 无页面: %s" % fn)
            except Exception as e:
                broken += 1
                details.append("PDF 无法打开: %s (%s)" % (fn, e))
    present = len(DELIVERABLES) - len(missing)
    if missing or broken:
        status = "fail"
    elif warn:
        status = "warn"
    else:
        status = "pass"
    summary = "%d/6 个交付文件齐全，%d 个命名/封装问题" % (present, warn)
    if broken:
        summary += "，%d 个损坏" % broken
    return {"id": "files", "title": "交付文件规格", "status": status,
            "summary": summary, "details": details[:30]}


def _violation_text(v):
    c = v.get("check")
    if c in ("overlap", "offpage", "kinsoku", "frame_overflow", "font_small"):
        return "%s=%s" % (c, v.get("count"))
    if c in ("blank", "text_low"):
        return "%s: 页 %s" % (c, v.get("pages"))
    if c == "fill_low":
        detail = v.get("detail")
        if detail:
            return "fill_low: " + ", ".join("p%s=%.0f%%" % (d.get("page"), 100 * d.get("fill", 0)) for d in detail[:8])
        return "fill_low: 页 %s" % (v.get("pages"),)
    if c == "toc":
        return "toc: entries=%s bad=%s" % (v.get("entries"), v.get("bad"))
    if c == "min_pages":
        return "页数 %s < 要求 %s" % (v.get("pages"), v.get("required"))
    if c == "titleblock":
        return "图签缺字段: %s" % (v.get("missing"),)
    if c == "collision":
        return "collision=%s %s" % (v.get("count"), v.get("counts") or {})
    return "%s: %s" % (c, {k: v[k] for k in v if k != "check"})


def _sup_cfg(spec):
    return (spec or {}).get("supervise") or {}


def _check_layout(found, spec, strict=True):
    defaults = (spec or {}).get("defaults") or {}
    sup = _sup_cfg(spec)
    if strict:
        fill_def = float(sup.get("fill_low", STRICT["fill_low"]))
        ign_def = sup.get("ignore_low_pages", STRICT["ignore_low_pages"])
        low_def = int(sup.get("text_low_min", STRICT["text_low_min"]))
    else:
        fill_def = float(defaults.get("fill_low", STRICT["fill_low"]))
        ign_def = defaults.get("ignore_low_pages", STRICT["ignore_low_pages"])
        low_def = int(defaults.get("text_low_min", STRICT["text_low_min"]))
    details = []
    per = {}
    n_pdf = 0
    n_bad = 0
    for k in PDF_KEYS:
        ent = found.get(k)
        if not ent:
            continue
        n_pdf += 1
        it = ent["item"] or {}
        fn = os.path.basename(ent["path"])
        if strict:
            fill_low, ignore, text_low_min = fill_def, ign_def, low_def
        else:
            fill_low = float(it.get("fill_low", fill_def))
            ignore = it.get("ignore_low_pages", ign_def)
            text_low_min = int(it.get("text_low_min", low_def))
        if isinstance(ignore, str):
            ignore = [int(x) for x in ignore.split(",") if x.strip()]
        try:
            rep = _qa.gate(ent["path"], toc_pages=it.get("toc_pages"), fill_low=fill_low,
                           ignore_low_pages=tuple(ignore), text_low_min=text_low_min,
                           min_pages=it.get("min_pages"), sheet=it.get("sheet"), collision=False)
        except Exception as e:
            n_bad += 1
            details.append("%s: 检查失败 %s" % (fn, e))
            per[k] = {"ok": False, "violations": 1}
            continue
        viols = [v for v in rep.get("violations", []) if v.get("check") != "collision"]
        per[k] = {"ok": not viols, "violations": len(viols), "summary": rep.get("summary", {})}
        if viols:
            n_bad += 1
            details.append("%s: %s" % (fn, "；".join(_violation_text(v) for v in viols[:6])))
    if n_pdf == 0:
        return {"id": "layout", "title": "版面与图纸", "status": "skip",
                "summary": "没有可检查的 PDF", "details": [], "files": per}
    status = "fail" if n_bad else "pass"
    summary = "%d/%d 个 PDF 通过版面/图纸检查" % (n_pdf - n_bad, n_pdf)
    return {"id": "layout", "title": "版面与图纸", "status": status,
            "summary": summary, "details": details[:30], "files": per}


def _check_collision(found, spec):
    """text vs stroked lines / dark fills / images and tight text-text overlaps."""
    sup = _sup_cfg(spec)
    max_hits = int(sup.get("collision_max", STRICT["collision_max"]))
    total = 0
    counts = {"text-text": 0, "text-stroke": 0, "text-fill": 0, "text-image": 0}
    details = []
    per = {}
    n_pdf = 0
    for k in PDF_KEYS:
        ent = found.get(k)
        if not ent:
            continue
        n_pdf += 1
        fn = os.path.basename(ent["path"])
        try:
            r = _audit.audit_collision(ent["path"])
        except Exception as e:
            details.append("%s: 碰撞检查失败 %s" % (fn, e))
            per[k] = {"ok": False, "error": str(e)}
            continue
        hits = r.get("hits", [])
        total += len(hits)
        for kk, vv in (r.get("counts") or {}).items():
            counts[kk] = counts.get(kk, 0) + vv
        per[k] = {"ok": not hits, "hits": len(hits), "counts": r.get("counts", {})}
        if hits:
            cc = r.get("counts") or {}
            details.append("%s: %d 处（%s）" % (fn, len(hits), "，".join("%s=%d" % (a, b) for a, b in cc.items() if b)))
            for h in hits[:8]:
                details.append("    p%s %s %r @(%.0f,%.0f)" % (h.get("page"), h.get("kind"), h.get("text", "")[:22],
                                                              h.get("x", 0), h.get("y", 0)))
    if n_pdf == 0:
        return {"id": "collision", "title": "文字与图元碰撞", "status": "skip",
                "summary": "没有可检查的 PDF", "details": [], "files": per}
    status = "fail" if total > max_hits else "pass"
    summary = "文字压线/压图/压深色块/重叠 共 %d 处（text-text=%d, text-stroke=%d, text-fill=%d, text-image=%d）" % (
        total, counts.get("text-text", 0), counts.get("text-stroke", 0), counts.get("text-fill", 0),
        counts.get("text-image", 0))
    return {"id": "collision", "title": "文字与图元碰撞（错位/文图重叠）", "status": status,
            "summary": summary, "details": details[:40], "counts": counts, "total": total, "files": per}


def _check_data(found, spec, metrics, sources):
    """facts / conflicts / source trace: catches mismatched or untraceable numbers."""
    sup = _sup_cfg(spec)
    details = []
    status = "pass"
    result = {"facts": None, "conflicts": None}
    if found.get("02"):
        try:
            pages = _pdf_text_pages(found["02"]["path"])
        except Exception as e:
            pages = []
            details.append("02 无法读取: %s" % e)
        if pages and metrics:
            fr = _data.check_facts(pages, metrics)
            result["facts"] = fr
            if not fr["ok"]:
                status = "fail"
                for f in fr["facts"]:
                    for mm in f["mismatches"]:
                        details.append("数据不一致: %s 记为 %s，GSSAP 指标为 %s（p%s: %s）" % (
                            f["label"], mm["found"], mm["expected"], mm["page"], mm["context"]))
            cr = _data.check_conflicts(pages)
            result["conflicts"] = cr
            if not cr["ok"]:
                status = "fail"
                for c in cr["conflicts"]:
                    details.append("同指标多处数值不一致: %s = %s（页 %s）" % (c["label"], c["values"], c["pages"]))
        elif pages and not metrics:
            details.append("未提供 GSSAP metrics，无法核对指标一致性")
            if status == "pass":
                status = "warn"
    else:
        details.append("缺少 02 计算书，无法核对指标")
        status = "warn"
    # ---- source trace (numbers with units must exist in GSSAP outputs / data JSON) ----
    src_text = None
    if sources:
        try:
            corpus = _data.load_corpus(sources)
            if corpus["chars"]:
                src_text = corpus["text"]
                result["corpus_files"] = len(corpus["files"])
        except Exception as e:
            details.append("源数据读取失败: %s" % e)
    if not src_text:
        details.append("未找到源数据（GSSAP 输出 / data/*.json），未做数字溯源")
        if status == "pass":
            status = "warn"
    else:
        allow = sup.get("allow_number_patterns") or []
        strict_books = sup.get("strict_books") or ["02"]
        idx = _data._number_index(src_text)
        for k in PDF_KEYS:
            ent = found.get(k)
            if not ent:
                continue
            try:
                pages = _pdf_text_pages(ent["path"])
            except Exception:
                continue
            sr = _data.check_sources(pages, src_text, allow_patterns=allow, index=idx)
            result["sources_" + k] = sr
            fn = os.path.basename(ent["path"])
            if sr["count"]:
                details.append("%s: %d/%d 个带单位数字未在源数据中找到（%.1f%%）" % (
                    fn, sr["count"], sr["total"], 100 * sr["ratio"]))
                for u in sr["unsourced"][:8]:
                    details.append("    p%s %s%s  … %s …" % (u["page"], u["value"], u["unit"], u["context"][:52]))
                if k in strict_books and (sr["ratio"] > 0.03 or sr["count"] >= 5):
                    status = "fail"
                elif status == "pass":
                    status = "warn"
    parts = []
    if result.get("facts"):
        parts.append("指标核对 %d 项" % len(result["facts"]["facts"]))
    if result.get("conflicts") is not None:
        parts.append("冲突 %d 处" % len(result["conflicts"]["conflicts"]))
    src_counts = {k: v["count"] for k, v in result.items() if k.startswith("sources_")}
    if src_counts:
        parts.append("未溯源数字 " + "，".join("%s=%d" % (k[-2:], v) for k, v in src_counts.items()))
    if not parts:
        parts.append("无可核对数据")
    return {"id": "data", "title": "数据一致性/溯源（防编造）", "status": status,
            "summary": "；".join(parts), "details": details[:40], **result}


def _check_integrity(found, spec, metrics):
    allow = (spec or {}).get("allow_text_patterns") or []
    hits = []
    details = []
    for k in PDF_KEYS:
        ent = found.get(k)
        if not ent:
            continue
        fn = os.path.basename(ent["path"])
        try:
            pages = _pdf_text_pages(ent["path"])
        except Exception as e:
            details.append("%s 无法读取: %s" % (fn, e))
            continue
        for pno, t in enumerate(pages, start=1):
            for h in scan_text(t, allow):
                hits.append({"file": fn, "page": pno, "rule": h["rule"], "label": h["label"],
                             "text": h["text"], "snippet": h["snippet"]})
    if found.get("01"):
        try:
            with zipfile.ZipFile(found["01"]["path"]) as z:
                for n in z.namelist():
                    if "readme" in n.lower():
                        blob = z.read(n).decode("utf-8", "replace")
                        for h in scan_text(blob, allow):
                            hits.append({"file": "01 zip:" + n, "page": 0, "rule": h["rule"],
                                         "label": h["label"], "text": h["text"], "snippet": h["snippet"]})
        except Exception:
            pass
    for h in hits[:30]:
        loc = h["file"] + ((" p%d" % h["page"]) if h["page"] else "")
        details.append("%s: [%s] %r … %s …" % (loc, h["label"], h["text"], h["snippet"]))
    trace = []
    if metrics and found.get("02"):
        try:
            txt = "\n".join(_pdf_text_pages(found["02"]["path"]))
            trace = _trace_values(txt, metrics)
        except Exception:
            pass
    for t in trace:
        details.append("指标核对: " + t["detail"])
    if hits:
        status = "fail"
        summary = "发现 %d 处占位/失败标记" % len(hits)
    elif trace:
        status = "warn"
        summary = "未发现占位/失败标记；%d 项指标值未在计算书中找到" % len(trace)
    else:
        status = "pass"
        summary = "未发现占位/失败标记" + ("，关键指标均能在计算书中找到" if metrics else "")
    return {"id": "integrity", "title": "内容完整性（占位/失败标记/指标核对）", "status": status,
            "summary": summary, "details": details[:40], "hits": len(hits),
            "trace_missing": trace}


def _check_provenance(directory, spec, base_dir, manifest):
    mp = _find_manifest(directory, spec, base_dir, manifest)
    configured = bool(manifest) or bool((spec or {}).get("provenance"))
    if not mp:
        return {"id": "provenance", "title": "计算溯源", "status": "fail" if configured else "skip",
                "summary": "未找到 run_manifest.json" + ("" if configured else "（未配置溯源检查）"),
                "details": [], "manifest": None, "verify": None}
    try:
        rep = _prov.verify_manifest(mp)
    except Exception as e:
        return {"id": "provenance", "title": "计算溯源", "status": "fail",
                "summary": "复核失败: %s" % e, "details": [], "manifest": mp, "verify": None}
    details = []
    for v in (rep.get("violations") or [])[:20]:
        detail = v.get("detail") or ""
        name = v.get("name") or ""
        details.append("%s%s%s" % (v.get("check"), (":" + name) if name else "", (" — " + detail) if detail else ""))
    ok = bool(rep.get("ok"))
    summary = "模型与输出均为本轮重建/重算（fresh_ok）" if ok else "%d 项溯源违规" % len(rep.get("violations") or [])
    return {"id": "provenance", "title": "计算溯源", "status": "pass" if ok else "fail",
            "summary": summary, "details": details, "manifest": mp, "verify": rep}


def _check_score(directory, manifest, min_score):
    try:
        rep = _score.score_dir(directory, spec=None, manifest=manifest, min_pass=min_score)
    except Exception as e:
        return {"id": "score", "title": "客观评分", "status": "warn",
                "summary": "评分失败: %s" % e, "details": [], "score": None, "grade": None}
    low = []
    for cname, c in (rep.get("categories") or {}).items():
        for it in c.get("items", []):
            try:
                if float(it.get("score", 0)) < float(it.get("max", 1)):
                    low.append("%s / %s: %s/%s %s" % (c.get("label", cname), it.get("label", ""),
                                                       it.get("score"), it.get("max"), it.get("note") or ""))
            except (TypeError, ValueError):
                pass
    return {"id": "score", "title": "客观评分", "status": "pass" if rep.get("pass") else "warn",
            "summary": "%.1f/100  %s 级" % (rep.get("score", 0), rep.get("grade", "?")),
            "details": low[:25], "score": rep.get("score"), "grade": rep.get("grade")}


# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------
def _auto_sources(directory, manifest, prj=None):
    """default source corpus: project data/*.json, metrics, and the GSSAP project dir."""
    d = directory.rstrip("\\/")
    base = os.path.dirname(d) if os.path.basename(d).lower() == "out" else d
    paths = []
    for cand in (os.path.join(base, "data"), os.path.join(base, "run_manifest.json"),
                 os.path.join(base, "metrics.json")):
        if os.path.exists(cand):
            paths.append(cand)
    if prj:
        pd = os.path.dirname(prj)
        if pd and os.path.isdir(pd):
            paths.append(pd)
    if manifest:
        md = os.path.dirname(os.path.abspath(manifest))
        if md and md not in paths:
            paths.append(md)
    return paths


def supervise(directory, spec=None, base_dir=None, manifest=None, metrics=None, min_score=60.0,
              sources=None, strict=True):
    """run all supervision checks on a deliverables directory; returns a JSON-able report.

    directory : folder containing ``01_*.zip`` + ``02..06_*.pdf`` (or its ``out/`` subfolder)
    spec      : optional qa spec dict (same shape as ``qa_spec.json``); thresholds, per-file
                checks, sheet checks and provenance manifest come from here
    base_dir  : base for relative paths in ``spec`` (default: the spec directory, else directory)
    manifest  : explicit run_manifest.json path (otherwise looked up from spec / directory)
    metrics   : metrics dict for the number trace (default: taken from the manifest if present)
    sources   : files/dirs used as the source corpus for the number trace (default: auto -
                project data/*.json, metrics and the GSSAP project directory)
    strict    : True (default) uses the strict layout thresholds (fill 0.55, cover/TOC only
                exempt, zero collision tolerance) instead of the qa spec thresholds
    """
    directory = os.path.abspath(directory)
    base_dir = os.path.abspath(base_dir) if base_dir else directory
    found = _discover(directory, spec, base_dir)
    prov = _check_provenance(directory, spec, base_dir, manifest)
    met = metrics if metrics is not None else ((prov.get("verify") or {}).get("metrics"))
    if isinstance(sources, str):
        sources = [x.strip() for x in sources.split(",") if x.strip()]
    prj = (prov.get("verify") or {}).get("prj")
    src = sources if sources is not None else _auto_sources(directory, prov.get("manifest"), prj)
    checks = [
        _check_files(found),
        _check_layout(found, spec, strict=strict),
        _check_collision(found, spec),
        _check_integrity(found, spec, met),
        _check_data(found, spec, met, src),
        prov,
        _check_score(directory, manifest, min_score),
    ]
    ok = all(c["status"] != "fail" for c in checks)
    counts = {s: sum(1 for c in checks if c["status"] == s) for s in ("pass", "warn", "fail", "skip")}
    return {"schema": SCHEMA, "directory": directory, "ok": ok, "counts": counts,
            "checks": checks,
            "files": {k: (found[k]["path"] if k in found else None) for k in DELIVERABLES}}


def format_report(rep):
    c = rep.get("counts", {})
    lines = ["supervise: %s  (%d pass, %d warn, %d fail, %d skip)" % (
        "PASS" if rep.get("ok") else "FAIL", c.get("pass", 0), c.get("warn", 0), c.get("fail", 0), c.get("skip", 0))]
    for chk in rep.get("checks", []):
        lines.append("[%s] %-11s %s" % (chk.get("status", "?").upper(), chk.get("id", ""), chk.get("summary", "")))
        det = chk.get("details") or []
        for d in det[:12]:
            lines.append("    - " + str(d))
        if len(det) > 12:
            lines.append("    ... %d more" % (len(det) - 12))
    return "\n".join(lines)
