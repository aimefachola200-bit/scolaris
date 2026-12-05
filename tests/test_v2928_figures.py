import io
import unittest
import figures as F
import export_doc as E


class T(unittest.TestCase):
    def test_toutes_les_figures(self):
        for n in F.FIGURES:
            self.assertTrue(F.svg(n).startswith("<svg"))
            self.assertEqual(F.png(n, 1)[:4], b"\x89PNG")

    def test_mots_cles(self):
        self.assertEqual(F.pour_lecon("Les feux tricolores")[0][0], "feu_tricolore")
        self.assertEqual(F.pour_lecon("Le verbe français"), [])
        self.assertTrue(any(f[0] == "billet" for f in F.pour_lecon("Le change : euros et dollars")))

    def test_export_word_pdf(self):
        b = E.blocs("<p>x</p>" + F.html("triangle"))
        self.assertIn("img", [x["type"] for x in b])
        import zipfile
        z = zipfile.ZipFile(io.BytesIO(E.docx(b, "t")))
        self.assertIn("word/media/image1.png", z.namelist())
        self.assertEqual(E.pdf(b, "t")[:4], b"%PDF")


if __name__ == "__main__":
    unittest.main()
