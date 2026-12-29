# -*- coding: utf-8 -*-
"""3099 : le nom du concepteur n'est plus imprime sur les documents (PDF, Word, Excel) ; il reste a l'ecran."""
import io
import unittest
import zipfile

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


class Dessin(canvas.Canvas):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.textes = []

    def drawRightString(self, x, y, t, *a, **k):
        self.textes.append(t)

    def drawCentredString(self, x, y, t, *a, **k):
        self.textes.append(t)


class SansConcepteur(unittest.TestCase):
    def test_pdf(self):
        import pdfs
        c = Dessin(io.BytesIO(), pagesize=A4)
        pdfs.mention_concepteur(c)
        pdfs.mention_pedagogique(c)
        self.assertEqual(c.textes, [])

    def test_docx(self):
        import export_doc as E
        d = E.docx(E.blocs("<p>Texte</p>"), "Titre", "")
        z = zipfile.ZipFile(io.BytesIO(d))
        tout = b"".join(z.read(n) for n in z.namelist() if n.endswith(".xml")).decode("utf-8", "ignore")
        self.assertNotIn("FACHOLA", tout)


if __name__ == "__main__":
    unittest.main()
