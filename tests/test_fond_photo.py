# -*- coding: utf-8 -*-
"""v2.9.96 : fond uni (blanc, bleu ciel, rose, gris) pour les photos d'identite : fichier present, branche, sans emoji, segmentation testee."""
import os, shutil, subprocess, sys, unittest
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))


def _lire(p):
    with open(os.path.join(RACINE, p), encoding="utf-8") as f:
        return f.read()


class TestFondPhoto(unittest.TestCase):
    def test_branchement(self):
        base = _lire("templates/base.html")
        self.assertIn("fond-photo.js", base)
        js = "static/scolaris.js" if os.path.exists(os.path.join(RACINE, "static/scolaris.js")) else "static/gescol.js"
        src = _lire(js)
        self.assertIn("FondPhoto.appliquer(c)", src)
        self.assertIn("FondPhoto.select()", src)
        self.assertLess(base.index("fond-photo.js"), base.index(os.path.basename(js)))

    def test_sans_emoji(self):
        import test_v125 as T
        for ligne in _lire("static/fond-photo.js").split("\n"):
            self.assertFalse(any(T._emoji(c) for c in ligne), ligne)

    @unittest.skipUnless(shutil.which("node"), "node absent")
    def test_segmentation(self):
        prog = (
            "const F=require(%r);"
            "const w=180,h=225,d=new Uint8ClampedArray(w*h*4);let x0=7;const r=()=>{x0=(x0*1664525+1013904223)>>>0;return x0/4294967296;};"
            "for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x;let c=[235,235,230];"
            "const ex=(x-w*.5)/(w*.17),ey=(y-h*.42)/(h*.22);if(ex*ex+ey*ey<=1)c=[205,150,120];"
            "else if(y>h*.62&&Math.abs(x-w*.5)<w*(.18+.32*(y-h*.62)/(h*.38)))c=[40,70,140];"
            "for(let k=0;k<3;k++)d[4*i+k]=c[k]+(r()-.5)*10;d[4*i+3]=255;}"
            "const a=F.segmenter(d,w,h);"
            "const u=new Uint8ClampedArray(w*h*4).fill(200);const b=F.segmenter(u,w,h);"
            "console.log(JSON.stringify({ok:!!a&&a.part>0.25&&a.part<0.5,uni:b===null,cles:Object.keys(F.COULEURS)}));"
        ) % os.path.join(RACINE, "static", "fond-photo.js")
        out = subprocess.run(["node", "-e", prog], capture_output=True, text=True, timeout=120)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn('"ok":true', out.stdout)
        self.assertIn('"uni":true', out.stdout)      # image sans sujet : rien n'est modifie
        self.assertIn("rose", out.stdout)


if __name__ == "__main__":
    unittest.main()
