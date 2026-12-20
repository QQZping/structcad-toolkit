# -*- coding: utf-8 -*-
"""PyMuPDF import shim.

Prefer ``import pymupdf`` (PyMuPDF >= 1.24 exposes this name); only fall back to the
legacy ``fitz`` alias when ``pymupdf`` is unavailable.  This matters on Python 3.10
where pip resolves PyMuPDF 1.28.x, whose ``fitz`` shim prints a deprecation notice to
**stdout** and would corrupt the MCP stdio JSON stream.
"""
try:
    import pymupdf as fitz  # noqa: F401
except Exception:  # pragma: no cover
    import fitz  # noqa: F401
