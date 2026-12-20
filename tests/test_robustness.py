# -*- coding: utf-8 -*-
"""Regression tests for the robustness fixes (slab guards, polygon slabs, NaN cleanup,
manifest lookup, DWG attribs, recovery cleanup).

Run:  python -m unittest discover -s tests -v
"""
import json
import math
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (ROOT, os.path.join(ROOT, "adapters", "gscad"), os.path.join(ROOT, "adapters", "autocad")):
    if p not in sys.path:
        sys.path.insert(0, p)

from structcad import drawing as dr, report, score  # noqa: E402


class TestModelSlabGuard(unittest.TestCase):
    def setUp(self):
        import model as gmodel
        self.gm = gmodel
        self.m = gmodel.Model(os.path.join(tempfile.gettempdir(), "t_gen", "Gen"))

    def test_small_span_rejected(self):
        # spans <= 2.0 m make GSSAP stop with nFreeDOF=0 -> must fail fast in Python
        with self.assertRaises(ValueError):
            self.m.slab([(0, 0, 0), (1.5, 0, 0), (1.5, 1.5, 0), (0, 1.5, 0)])
        with self.assertRaises(ValueError):
            self.m.slab([(0, 0, 0), (2.0, 0, 0), (2.0, 3.0, 0), (0, 3.0, 0)])

    def test_too_many_vertices_rejected(self):
        pts = [(5 + 4 * math.cos(2 * math.pi * i / 16), 5 + 4 * math.sin(2 * math.pi * i / 16), 0) for i in range(16)]
        with self.assertRaises(ValueError):
            self.m.slab(pts)

    def test_valid_slab_accepted(self):
        self.m.slab([(0, 0, 0), (3.0, 0, 0), (3.0, 4.0, 0), (0, 4.0, 0)], T=0.12, loads={1: 2, 2: 2})
        self.assertTrue(any(l.startswith("SLAB 4 0.12") for l in self.m.lines))

    def test_rc_notes(self):
        self.assertIn("HEAP", self.gm.rc_note(0xC0000374))
        self.assertIn("GSP", self.gm.rc_note(0xC0000409))
        self.assertEqual(self.gm.rc_note(0), "")


class TestDrawingCompat(unittest.TestCase):
    def test_draw_slabs_accepts_polygons_and_rects(self):
        from reportlab.pdfgen import canvas
        tmp = tempfile.mktemp(suffix=".pdf")
        c = canvas.Canvas(tmp, pagesize=(400, 300))
        v = dr.View(c, 0, 0, 10, 10, (10, 10, 390, 290))
        dr.draw_slabs(v, [{"x0": 1, "y0": 1, "x1": 3, "y1": 3},
                          [(5, 5), (8, 5), (8, 7), (6, 7), (6, 9), (5, 9)]])
        c.save()
        self.assertGreater(os.path.getsize(tmp), 0)
        os.remove(tmp)

    def test_canvas_table_max_width(self):
        from reportlab.pdfgen import canvas
        tmp = tempfile.mktemp(suffix=".pdf")
        c = canvas.Canvas(tmp, pagesize=(400, 300))
        yb = dr.canvas_table(c, 10, 250, [["a", "b", "c"], ["1", "2", "3"]], [100, 100, 100],
                             row_h=14, fs=7, max_width=150)
        self.assertIsInstance(yb, (int, float))
        self.assertLess(yb, 250)
        c.save()
        os.remove(tmp)


class TestReportFixes(unittest.TestCase):
    def test_gssap_clean_nan(self):
        import pymupdf
        tmp = tempfile.mktemp(suffix=".pdf")
        bk = report.Book(tmp, title="t", header="h")
        bk.cover([("标题", 20, report.HEI)])
        bk.h1("1  测试")
        bk.gssap("1.振动周期\n\n  振型号  周期(秒)\n       1  -nan(ind)  nan\n       2  1.25  0.30\n")
        bk.build(toc_title="目  录")
        doc = pymupdf.open(tmp)
        text = "".join(p.get_text() for p in doc)
        doc.close()
        os.remove(tmp)
        self.assertNotIn("-nan", text)
        self.assertIn("—", text)

    def test_toc_long_title_fits(self):
        import pymupdf
        tmp = tempfile.mktemp(suffix=".pdf")
        bk = report.Book(tmp, title="t", header="h")
        bk.cover([("标题", 20, report.HEI)])
        bk.h1("Q4：裙楼错层、标准层平面较大内凹等超限项的设计处理以及更多更长的标题文字测试")
        bk.p("正文" * 60)
        bk.build(toc_title="目  录")
        doc = pymupdf.open(tmp)
        self.assertGreaterEqual(len(doc), 3)
        doc.close()
        os.remove(tmp)


class TestManifestLookup(unittest.TestCase):
    def test_parent_dir_manifest_found(self):
        d = tempfile.mkdtemp()
        out = os.path.join(d, "out")
        os.makedirs(out)
        man = os.path.join(d, "run_manifest.json")
        with open(man, "w", encoding="utf-8") as f:
            json.dump({"schema": "structcad-run-manifest/2"}, f)
        self.assertEqual(os.path.abspath(score._find_manifest(out, {}, None)), os.path.abspath(man))


class TestDwgAttribs(unittest.TestCase):
    def test_insert_attribs_exported(self):
        try:
            import ezdxf
        except Exception:
            self.skipTest("ezdxf not installed")
        import dwg_extract
        doc = ezdxf.new("R2010")
        blk = doc.blocks.new(name="BUBBLE")
        blk.add_attdef("A", (0, 0), dxfattribs={"height": 2.5})
        ins = doc.modelspace().add_blockref("BUBBLE", (10, 20))
        ins.add_attrib("A", "5-1", (10, 20))
        dxf = tempfile.mktemp(suffix=".dxf")
        doc.saveas(dxf)
        try:
            data = dwg_extract.extract_dxf(dxf)
        finally:
            os.remove(dxf)
        self.assertTrue(data["inserts"])
        self.assertEqual(data["inserts"][0].get("attribs", {}).get("A"), "5-1")


class TestRecoveryCleanup(unittest.TestCase):
    def test_back_folder_removed(self):
        try:
            import pipeline
        except Exception as e:  # pragma: no cover
            self.skipTest("pipeline import failed: %s" % e)
        d = tempfile.mkdtemp()
        back = os.path.join(d, "Back")
        os.makedirs(back)
        with open(os.path.join(back, "x.bak"), "w") as f:
            f.write("x")
        removed = pipeline._clean_recovery(d)
        self.assertEqual(len(removed), 1)
        self.assertFalse(os.path.exists(back))


if __name__ == "__main__":
    unittest.main()
