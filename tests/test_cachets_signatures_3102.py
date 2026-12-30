# -*- coding: utf-8 -*-
"""3102 : le bouton « Cachets » masque aussi les signatures (images) dans les PDF."""
import base64
import io
import os
import tempfile
import unittest

os.environ.setdefault("GESCOL_DATA", tempfile.mkdtemp())
os.environ.setdefault("SCOLARIS_DATA", tempfile.mkdtemp())

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


class T(unittest.TestCase):
    def rendu(self, cookie):
        from app import app
        import pdfs
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        app.config["TESTING"] = True
        buf = io.BytesIO()
        with app.test_request_context("/", headers={"Cookie": "sans_cachet=1"} if cookie else {}):
            c = canvas.Canvas(buf, pagesize=A4)
            c.translate(100, 400)
            bl = pdfs._BlocSignatures([("L'enseignant(e)", "NOM", ImageReader(io.BytesIO(PNG)), False)], 300)
            bl.canv = c
            bl.draw()
            c.showPage()
            c.save()
        return buf.getvalue()

    def test_signature_masquee(self):
        avec, sans = self.rendu(False), self.rendu(True)
        self.assertIn(b"/Subtype /Image", avec)
        self.assertNotIn(b"/Subtype /Image", sans)


if __name__ == "__main__":
    unittest.main()
