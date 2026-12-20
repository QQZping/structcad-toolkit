# -*- coding: utf-8 -*-
"""Tests for structcad.supervise (the read-only deliverables supervisor)."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from structcad import supervise as sup  # noqa: E402


def _make_pdf(path, body="正文内容，结构计算书示例。", title="t"):
    from structcad import report
    bk = report.Book(path, title=title, header="h")
    bk.cover([("测试文档", 20, report.HEI)])
    bk.h1("1  测试章节")
    bk.p(body)
    bk.build(toc_title="目  录")
    return path


class TestScanText(unittest.TestCase):
    def test_detects_placeholders_and_failures(self):
        hits = sup.scan_text("这里待补充。TODO 后续；值 = -nan(ind)；错误 #REF!；占位 ???")
        rules = {h["rule"] for h in hits}
        self.assertIn("pending", rules)
        self.assertIn("todo", rules)
        self.assertIn("nan", rules)
        self.assertIn("excel_error", rules)
        self.assertIn("xxx", rules)

    def test_clean_text_has_no_hits(self):
        self.assertEqual(sup.scan_text("混凝土强度等级为 C30，钢筋 HRB400，周期 1.25s。"), [])
        self.assertEqual(sup.scan_text("finance manager, banana"), [])

    def test_allow_pattern_whitelists(self):
        hits = sup.scan_text("设计说明：待定标高见平面图。", allow=[r"见平面图"])
        self.assertEqual(hits, [])
        self.assertTrue(sup.scan_text("设计说明：待定标高见平面图。"))


class TestTrace(unittest.TestCase):
    def test_missing_metric_flagged(self):
        m = {"summary": {"T1_s": 7.44, "total_weight_kn": 262619, "total_floors": 34}}
        miss = sup._trace_values("第一周期为 1.05s，共 10 层。", m)
        keys = {x["key"] for x in miss}
        self.assertIn("T1_s", keys)
        self.assertIn("total_floors", keys)

    def test_present_metric_not_flagged(self):
        m = {"summary": {"T1_s": 7.44, "total_weight_kn": 262619, "total_floors": 34}}
        miss = sup._trace_values("第一周期 7.44s，总重力荷载代表值 262,619 kN，共 34 个自然层。", m)
        self.assertEqual(miss, [])


class TestSupervise(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.out = os.path.join(self.dir, "out")
        os.makedirs(self.out)

    def test_clean_pdf_passes_integrity_but_missing_files_fail(self):
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"))
        rep = sup.supervise(self.dir)
        chk = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(chk["integrity"]["status"], "pass")
        self.assertEqual(chk["files"]["status"], "fail")   # 01, 03..06 missing
        self.assertFalse(rep["ok"])
        self.assertIn("缺失", " ".join(chk["files"]["details"]))

    def test_placeholder_pdf_fails_integrity(self):
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"), body="本节内容待补充，后续完善。")
        rep = sup.supervise(self.dir)
        chk = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(chk["integrity"]["status"], "fail")
        self.assertGreater(chk["integrity"]["hits"], 0)
        self.assertTrue(any("待补充" in d for d in chk["integrity"]["details"]))

    def test_spec_thresholds_and_manifest_lookup(self):
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"))
        spec = {"files": [{"name": "02_计算书.pdf", "path": "out/02_计算书.pdf", "min_pages": 99}]}
        rep = sup.supervise(self.dir, spec=spec, base_dir=self.dir)
        chk = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(chk["layout"]["status"], "fail")
        self.assertIn("页数", " ".join(chk["layout"]["details"]))
        # no manifest + provenance configured -> fail
        spec2 = {"files": [], "provenance": {"manifest": "run_manifest.json"}}
        rep2 = sup.supervise(self.dir, spec=spec2, base_dir=self.dir)
        chk2 = {c["id"]: c for c in rep2["checks"]}
        self.assertEqual(chk2["provenance"]["status"], "fail")

    def test_report_text_renders(self):
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"))
        rep = sup.supervise(self.dir)
        txt = sup.format_report(rep)
        self.assertIn("supervise:", txt)
        self.assertIn("[FAIL] files", txt)

    def test_mcp_lists_supervise_tool(self):
        from structcad import mcp_server
        resp = mcp_server.handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        names = [t["name"] for t in resp["result"]["tools"]]
        self.assertIn("deliverable_supervise", names)
        self.assertEqual(len(names), len(set(names)))


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------------------
# strengthened supervision: collision (text vs graphics), data consistency
# ---------------------------------------------------------------------------
class TestCollision(unittest.TestCase):
    def _pdf(self, draw):
        from reportlab.pdfgen import canvas
        path = tempfile.mktemp(suffix=".pdf")
        c = canvas.Canvas(path, pagesize=(400, 300))
        draw(c)
        c.save()
        return path

    def test_clean_page_has_no_collision(self):
        from structcad import audit
        p = self._pdf(lambda c: (c.setFont("Helvetica", 12), c.drawString(40, 200, "CLEAN TEXT")))
        try:
            r = audit.audit_collision(p)
            self.assertEqual(r["hits"], [])
            self.assertTrue(r["ok"])
        finally:
            os.remove(p)

    def test_text_over_line_detected(self):
        from structcad import audit
        def draw(c):
            c.setLineWidth(0.8)
            c.line(20, 100, 250, 100)
            c.setFont("Helvetica", 12)
            c.drawString(50, 97, "TEXT OVER LINE")
        p = self._pdf(draw)
        try:
            r = audit.audit_collision(p)
            self.assertGreaterEqual(r["counts"]["text-stroke"], 1)
            self.assertFalse(r["ok"])
            self.assertTrue(any(h["kind"] == "text-stroke" for h in r["hits"]))
        finally:
            os.remove(p)

    def test_text_on_dark_fill_detected(self):
        from structcad import audit
        def draw(c):
            c.setFillGray(0.15)
            c.rect(20, 100, 160, 50, stroke=0, fill=1)
            c.setFillGray(1)
            c.setFont("Helvetica", 12)
            c.drawString(40, 120, "ON DARK")
        p = self._pdf(draw)
        try:
            r = audit.audit_collision(p)
            self.assertGreaterEqual(r["counts"]["text-fill"], 1)
            self.assertTrue(any(h["kind"] == "text-fill" for h in r["hits"]))
        finally:
            os.remove(p)

    def test_light_fill_is_not_flagged(self):
        from structcad import audit
        def draw(c):
            c.setFillGray(0.92)
            c.rect(20, 100, 160, 50, stroke=0, fill=1)
            c.setFillGray(0)
            c.setFont("Helvetica", 12)
            c.drawString(40, 120, "ON LIGHT")
        p = self._pdf(draw)
        try:
            r = audit.audit_collision(p)
            self.assertEqual(r["counts"]["text-fill"], 0)
        finally:
            os.remove(p)

    def test_text_text_overlap_detected(self):
        from structcad import audit
        def draw(c):
            c.setFont("Helvetica", 12)
            c.drawString(50, 100, "ABCDEFGHIJ")
            c.drawString(58, 100, "ABCDEFGHIJ")
        p = self._pdf(draw)
        try:
            r = audit.audit_collision(p)
            self.assertGreaterEqual(r["counts"]["text-text"], 1)
        finally:
            os.remove(p)


class TestDataAudit(unittest.TestCase):
    METRICS = {"summary": {"T1_s": 7.436, "total_weight_kn": 252990, "torsion_to_translation_ratio": 0.5785,
                           "total_floors": 34, "seismic_max_interstory_drift_angle": "1/527",
                           "wind_max_interstory_drift_angle": "1/96"}}

    def test_facts_match(self):
        from structcad import data_audit as da
        pages = ["第一周期 7.44 s，结构总重力荷载代表值 252990 kN，周期比 0.58，共 34 个自然层。"
                 "多遇地震作用下最大层间位移角为 1/527。"]
        r = da.check_facts(pages, self.METRICS)
        self.assertTrue(r["ok"], r)

    def test_facts_mismatch_detected(self):
        from structcad import data_audit as da
        r = da.check_facts(["第一周期 1.05 s 偏长。"], self.METRICS)
        self.assertFalse(r["ok"])
        t1 = [f for f in r["facts"] if f["key"] == "T1_s"][0]
        self.assertEqual(len(t1["mismatches"]), 1)
        self.assertEqual(t1["mismatches"][0]["found"], 1.05)

    def test_limit_numbers_are_not_facts(self):
        from structcad import data_audit as da
        r = da.check_facts(["层间位移角应满足 1/1000 的限值要求。"], self.METRICS)
        self.assertTrue(r["ok"], r)

    def test_conflict_detected(self):
        from structcad import data_audit as da
        r = da.check_conflicts(["第一周期 7.44 s。", "另一处又写第一周期 1.05 s。"])
        self.assertFalse(r["ok"])
        self.assertEqual(r["conflicts"][0]["key"], "T1_s")

    def test_no_conflict_when_consistent(self):
        from structcad import data_audit as da
        r = da.check_conflicts(["第一周期 7.44 s。", "汇总表：第一周期 7.44 s。"])
        self.assertTrue(r["ok"], r)

    def test_sources_trace(self):
        from structcad import data_audit as da
        corpus = "T1=7.44 总重力 252990 kN 混凝土 C30 桩长 20.24 m"
        pages = ["第一周期 7.44 s，总重力 252990 kN，桩长 20.24 m；跨度 3.50 m。"]
        r = da.check_sources(pages, corpus)
        vals = {u["value"] for u in r["unsourced"]}
        self.assertIn("3.50", vals)
        self.assertNotIn("7.44", vals)
        self.assertNotIn("252990", vals)
        self.assertGreater(r["total"], r["count"])

    def test_sources_skip_limit_context(self):
        from structcad import data_audit as da
        r = da.check_sources(["层间位移角应满足 1/1000 的限值要求。"], "T1=7.44")
        self.assertEqual(r["count"], 0, r)

    def test_load_corpus_skips_raw_and_big(self):
        from structcad import data_audit as da
        d = tempfile.mkdtemp()
        with open(os.path.join(d, "a.txt"), "w", encoding="utf-8") as f:
            f.write("T1=7.44")
        with open(os.path.join(d, "plan_raw.json"), "w", encoding="utf-8") as f:
            f.write('{"x": 1.234}')
        c = da.load_corpus([d])
        self.assertIn("7.44", c["text"])
        self.assertNotIn("1.234", c["text"])
        self.assertEqual([os.path.basename(x) for x in c["files"]], ["a.txt"])


class TestSuperviseStrict(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.out = os.path.join(self.dir, "out")
        os.makedirs(self.out)

    def test_collision_check_fails_on_overlap(self):
        from reportlab.pdfgen import canvas
        p = os.path.join(self.out, "02_计算书.pdf")
        c = canvas.Canvas(p, pagesize=(400, 300))
        c.setFont("Helvetica", 12)
        c.drawString(50, 150, "ABCDEFGHIJ")
        c.drawString(56, 150, "ABCDEFGHIJ")
        c.showPage()
        c.save()
        rep = sup.supervise(self.dir)
        chk = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(chk["collision"]["status"], "fail")
        self.assertGreater(chk["collision"]["total"], 0)

    def test_data_check_fails_on_mismatch(self):
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"), body="第一周期 1.05 s，结构总重力荷载代表值 123456 kN。")
        metrics = {"summary": {"T1_s": 7.44, "total_weight_kn": 252990}}
        rep = sup.supervise(self.dir, metrics=metrics, sources=[])
        chk = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(chk["data"]["status"], "fail")
        self.assertTrue(any("数据不一致" in d for d in chk["data"]["details"]), chk["data"]["details"])

    def test_data_check_flags_unsourced_number(self):
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"), body="第一周期 7.44 s，总重力 252990 kN，跨度 99.99 m。")
        d = tempfile.mkdtemp()
        src = os.path.join(d, "metrics.txt")
        with open(src, "w", encoding="utf-8") as f:
            f.write("T1=7.44 total 252990 kN")
        metrics = {"summary": {"T1_s": 7.44, "total_weight_kn": 252990}}
        rep = sup.supervise(self.dir, metrics=metrics, sources=[src])
        chk = {c["id"]: c for c in rep["checks"]}
        self.assertEqual(chk["data"]["status"], "fail")
        self.assertTrue(any("99.99" in d for d in chk["data"]["details"]), chk["data"]["details"])

    def test_strict_fill_default_vs_lax_spec(self):
        # 3-page book: cover, TOC, then a body page with a single short paragraph (low fill)
        _make_pdf(os.path.join(self.out, "02_计算书.pdf"), body="短正文。")
        lax = {"defaults": {"fill_low": 0.05, "text_low_min": 5, "ignore_low_pages": [1, 2]}}
        strict_rep = sup.supervise(self.dir, spec=lax, strict=True)
        lax_rep = sup.supervise(self.dir, spec=lax, strict=False)
        s_chk = {c["id"]: c for c in strict_rep["checks"]}
        l_chk = {c["id"]: c for c in lax_rep["checks"]}
        self.assertEqual(s_chk["layout"]["status"], "fail")
        self.assertEqual(l_chk["layout"]["status"], "pass")
