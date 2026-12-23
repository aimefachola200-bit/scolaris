/* Fond uni pour photos d'identite (blanc, bleu ciel, rose, gris) - sans modele, sans reseau, fonctionne hors ligne.
   Principe : sujet suppose au centre (cadre guide) ; couleurs du fond apprises sur les bords, couleurs du sujet apprises au centre ;
   segmentation par regroupement de couleurs + lissage spatial (type GrabCut simplifie), composant connexe central, bord adouci.
   FondPhoto.traiter(canvas, couleur) -> true si le fond a ete remplace, false si le sujet n'a pas ete reconnu (photo laissee telle quelle). */
(function (racine) {
  'use strict';
  var COULEURS = { blanc: [255, 255, 255], bleu: [135, 195, 235], rose: [248, 190, 210], gris: [200, 200, 205] };

  function kmeans(pts, k, it) {
    if (pts.length < k) k = Math.max(1, pts.length);
    var c = [], i, j, t;
    for (i = 0; i < k; i++) c.push(pts[Math.floor((i + 0.5) * pts.length / k)].slice());
    var aff = new Int32Array(pts.length);
    for (t = 0; t < it; t++) {
      var s = [], n = [];
      for (j = 0; j < k; j++) { s.push([0, 0, 0]); n.push(0); }
      for (i = 0; i < pts.length; i++) {
        var b = 0, bd = 1e18;
        for (j = 0; j < k; j++) { var d = d2(pts[i], c[j]); if (d < bd) { bd = d; b = j; } }
        aff[i] = b; n[b]++; s[b][0] += pts[i][0]; s[b][1] += pts[i][1]; s[b][2] += pts[i][2];
      }
      for (j = 0; j < k; j++) if (n[j]) c[j] = [s[j][0] / n[j], s[j][1] / n[j], s[j][2] / n[j]];
    }
    // variance par amas (plancher pour ne pas etre trop strict)
    var v = [], m = [];
    for (j = 0; j < k; j++) { v.push(0); m.push(0); }
    for (i = 0; i < pts.length; i++) { v[aff[i]] += d2(pts[i], c[aff[i]]); m[aff[i]]++; }
    var out = [];
    for (j = 0; j < k; j++) if (m[j] > 2) out.push({ c: c[j], v: Math.max(v[j] / (3 * m[j]), 60), w: m[j] / pts.length });
    return out;
  }
  function d2(a, b) { var x = a[0] - b[0], y = a[1] - b[1], z = a[2] - b[2]; return x * x + y * y + z * z; }
  function cout(p, modele) {
    var best = 1e18;
    for (var j = 0; j < modele.length; j++) {
      var m = modele[j], q = d2(p, m.c) / (2 * m.v) + 0.5 * Math.log(m.v) - Math.log(m.w + 1e-3);
      if (q < best) best = q;
    }
    return best;
  }

  /* data : tableau RGBA, w x h. Retourne {masque: Float32Array alpha 0..1, part: part du sujet} ou null. */
  function segmenter(data, w, h) {
    var N = w * h, x, y, i, px = [];
    for (i = 0; i < N; i++) px.push([data[4 * i], data[4 * i + 1], data[4 * i + 2]]);
    // semences : sujet sur, fond sur
    var sur = new Uint8Array(N); // 0 inconnu, 1 sujet, 2 fond
    var cx = w * 0.5, cy = h * 0.46, ax = w * 0.13, ay = h * 0.17;
    for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
      var ex = (x - cx) / ax, ey = (y - cy) / ay;
      if (ex * ex + ey * ey <= 1) sur[y * w + x] = 1;                                   // coeur du visage
      else if (y > h * 0.8 && Math.abs(x - cx) < w * 0.2) sur[y * w + x] = 1;           // buste
      else if (x < w * 0.05 || x > w * 0.95 || y < h * 0.04) sur[y * w + x] = 2;        // bords gauche, droit, haut
      else if (y < h * 0.3 && (x < w * 0.12 || x > w * 0.88)) sur[y * w + x] = 2;
    }
    var fp = [], bp = [], cs = [0, 0, 0], cn = 0, bs = [0, 0, 0], bn = 0;
    for (i = 0; i < N; i++) {
      if (sur[i] === 1 && ((i % w) - cx) * ((i % w) - cx) / (ax * ax) + (Math.floor(i / w) - cy) * (Math.floor(i / w) - cy) / (ay * ay) <= 1) { cs[0] += px[i][0]; cs[1] += px[i][1]; cs[2] += px[i][2]; cn++; }
      else if (sur[i] === 2) { bs[0] += px[i][0]; bs[1] += px[i][1]; bs[2] += px[i][2]; bn++; }
    }
    if (cn < 20 || bn < 20) return null;
    var dc = Math.sqrt(d2([cs[0] / cn, cs[1] / cn, cs[2] / cn], [bs[0] / bn, bs[1] / bn, bs[2] / bn]));
    if (dc < 28) return null;          // visage et fond de meme couleur : impossible de les separer, photo laissee telle quelle
    for (i = 0; i < N; i++) { if (sur[i] === 1) fp.push(px[i]); else if (sur[i] === 2) bp.push(px[i]); }
    if (fp.length < 50 || bp.length < 50) return null;
    var lab = new Uint8Array(N), it, k;
    for (i = 0; i < N; i++) lab[i] = sur[i] === 1 ? 1 : 0;
    var mf = kmeans(fp, 4, 6), mb = kmeans(bp, 5, 6);
    for (it = 0; it < 4; it++) {
      // cout unaire + a priori de position (le sujet n'est pas colle aux angles du haut)
      var uF = new Float32Array(N), uB = new Float32Array(N);
      for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
        i = y * w + x;
        var ex2 = (x - w * 0.5) / (w * 0.5), ey2 = (y - h * 0.62) / (h * 0.72), r = Math.sqrt(ex2 * ex2 + ey2 * ey2);
        uF[i] = cout(px[i], mf) + (r > 1 ? 2.5 * (r - 1) : 0);
        uB[i] = cout(px[i], mb);
        if (sur[i] === 1) { uB[i] = 1e4; } else if (sur[i] === 2) { uF[i] = 1e4; }
      }
      for (i = 0; i < N; i++) lab[i] = uF[i] < uB[i] ? 1 : 0;
      // lissage spatial pondere par le contraste
      for (k = 0; k < 6; k++) {
        for (y = 1; y < h - 1; y++) for (x = 1; x < w - 1; x++) {
          i = y * w + x;
          var s1 = 0, s0 = 0, nb = [i - 1, i + 1, i - w, i + w], q;
          for (q = 0; q < 4; q++) {
            var wgt = 1.6 * Math.exp(-d2(px[i], px[nb[q]]) / 900);
            if (lab[nb[q]] === 1) s0 += wgt; else s1 += wgt;   // voisin sujet : etiqueter fond coute s0
          }
          lab[i] = (uF[i] + s1) < (uB[i] + s0) ? 1 : 0;
        }
      }
      // reapprentissage des couleurs
      fp = []; bp = [];
      for (i = 0; i < N; i++) { if (lab[i] === 1) fp.push(px[i]); else bp.push(px[i]); }
      if (fp.length < 50 || bp.length < 50) return null;
      if (fp.length > 4000) fp = fp.filter(function (_, j) { return j % Math.ceil(fp.length / 4000) === 0; });
      if (bp.length > 4000) bp = bp.filter(function (_, j) { return j % Math.ceil(bp.length / 4000) === 0; });
      mf = kmeans(fp, 4, 4); mb = kmeans(bp, 5, 4);
    }
    // composante connexe contenant le coeur du visage, remplissage des trous, ouverture
    var comp = new Uint8Array(N), pile = [], deb = Math.round(cy) * w + Math.round(cx);
    if (!lab[deb]) { for (i = 0; i < N; i++) if (sur[i] === 1 && lab[i]) { deb = i; break; } }
    if (!lab[deb]) return null;
    for (i = 0; i < N; i++) { if (sur[i] === 1 && lab[i]) { comp[i] = 1; pile.push(i); } }   // coeur du visage et buste (relies ou non par le cou)
    comp[deb] = 1; pile.push(deb);
    while (pile.length) {
      var p = pile.pop(), pxx = p % w, nbs = [];
      if (pxx > 0) nbs.push(p - 1); if (pxx < w - 1) nbs.push(p + 1); if (p >= w) nbs.push(p - w); if (p < N - w) nbs.push(p + w);
      for (var m = 0; m < nbs.length; m++) if (lab[nbs[m]] && !comp[nbs[m]]) { comp[nbs[m]] = 1; pile.push(nbs[m]); }
    }
    // trous : fond non relie aux bords = sujet
    var ext = new Uint8Array(N); pile = [];
    for (x = 0; x < w; x++) { if (!comp[x]) { ext[x] = 1; pile.push(x); } }
    for (y = 0; y < h; y++) { if (!comp[y * w]) { ext[y * w] = 1; pile.push(y * w); } if (!comp[y * w + w - 1]) { ext[y * w + w - 1] = 1; pile.push(y * w + w - 1); } }
    while (pile.length) {
      var p2 = pile.pop(), x2 = p2 % w, nb2 = [];
      if (x2 > 0) nb2.push(p2 - 1); if (x2 < w - 1) nb2.push(p2 + 1); if (p2 >= w) nb2.push(p2 - w); if (p2 < N - w) nb2.push(p2 + w);
      for (var m2 = 0; m2 < nb2.length; m2++) if (!comp[nb2[m2]] && !ext[nb2[m2]]) { ext[nb2[m2]] = 1; pile.push(nb2[m2]); }
    }
    var tot = 0, bord = 0;
    for (i = 0; i < N; i++) { if (!ext[i]) { comp[i] = 1; tot++; } }
    for (x = 0; x < w; x++) { if (comp[x]) bord++; }
    var part = tot / N;
    if (part < 0.08 || part > 0.82 || bord > w * 0.6) return null;
    // adoucissement du bord (flou 3x3 repete) -> alpha
    var a = new Float32Array(N), b2 = new Float32Array(N);
    for (i = 0; i < N; i++) a[i] = comp[i];
    for (k = 0; k < 2; k++) {
      for (y = 1; y < h - 1; y++) for (x = 1; x < w - 1; x++) {
        i = y * w + x;
        b2[i] = (a[i] * 4 + a[i - 1] + a[i + 1] + a[i - w] + a[i + w] + (a[i - w - 1] + a[i - w + 1] + a[i + w - 1] + a[i + w + 1]) * 0.5) / 8;
      }
      for (y = 1; y < h - 1; y++) for (x = 1; x < w - 1; x++) a[y * w + x] = b2[y * w + x];
    }
    return { alpha: a, part: part };
  }

  /* Applique le fond a un canvas (modifie le canvas). */
  function traiter(canvas, couleur) {
    var rgb = COULEURS[couleur];
    if (!rgb) return false;
    var W = canvas.width, H = canvas.height, ctx = canvas.getContext('2d');
    var f = Math.min(1, 200 / Math.max(W, H)), w = Math.max(32, Math.round(W * f)), h = Math.max(32, Math.round(H * f));
    var pt = document.createElement('canvas'); pt.width = w; pt.height = h;
    var pc = pt.getContext('2d'); pc.drawImage(canvas, 0, 0, w, h);
    var r;
    try { r = segmenter(pc.getImageData(0, 0, w, h).data, w, h); } catch (e) { r = null; }
    if (!r) return false;
    var mk = document.createElement('canvas'); mk.width = w; mk.height = h;
    var mc = mk.getContext('2d'), mi = mc.createImageData(w, h);
    for (var i = 0; i < w * h; i++) { mi.data[4 * i + 3] = Math.round(255 * r.alpha[i]); }
    mc.putImageData(mi, 0, 0);
    var gr = document.createElement('canvas'); gr.width = W; gr.height = H;
    var gx = gr.getContext('2d'); gx.imageSmoothingEnabled = true; gx.imageSmoothingQuality = 'high'; gx.drawImage(mk, 0, 0, W, H);
    var al = gx.getImageData(0, 0, W, H).data, im = ctx.getImageData(0, 0, W, H), d = im.data;
    for (var j = 0; j < W * H; j++) {
      var a = al[4 * j + 3] / 255;
      d[4 * j] = d[4 * j] * a + rgb[0] * (1 - a); d[4 * j + 1] = d[4 * j + 1] * a + rgb[1] * (1 - a); d[4 * j + 2] = d[4 * j + 2] * a + rgb[2] * (1 - a); d[4 * j + 3] = 255;
    }
    ctx.putImageData(im, 0, 0);
    return true;
  }


  /* ---- reglage memorise (par appareil) et selecteur ---- */
  var CLE = 'fond-photo';
  function choix() { try { var v = localStorage.getItem(CLE); return COULEURS[v] ? v : 'aucun'; } catch (e) { return 'aucun'; } }
  function regler(v) { try { localStorage.setItem(CLE, COULEURS[v] ? v : 'aucun'); } catch (e) { /* stockage indisponible */ } }
  function select() {
    var c = choix(), o = [['aucun', 'Fond : tel quel'], ['blanc', 'Fond blanc'], ['bleu', 'Fond bleu ciel'], ['rose', 'Fond rose'], ['gris', 'Fond gris']];
    return '<select class="pc-fond" aria-label="Fond de la photo" title="Remplace le fond de la photo par une couleur unie">' +
      o.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === c ? ' selected' : '') + '>' + x[1] + '</option>'; }).join('') + '</select>';
  }
  /* message : toast de l'application s'il existe, sinon petit bandeau */
  function avis(msg) {
    var T = (window.SCOLARIS && window.SCOLARIS.toast) || (window.GESCOL && window.GESCOL.toast);
    if (T) { T(msg, false); return; }
    try {
      var d = document.createElement('div');
      d.textContent = msg; d.setAttribute('role', 'status');
      d.style.cssText = 'position:fixed;left:50%;bottom:24px;transform:translateX(-50%);max-width:90%;background:#1d2939;color:#fff;padding:10px 14px;border-radius:10px;font-size:.9rem;z-index:2147483000;text-align:center';
      document.body.appendChild(d); setTimeout(function () { d.remove(); }, 5000);
    } catch (e) { /* hors navigateur */ }
  }
  /* element DOM du selecteur (pour les applications qui construisent leur interface en JavaScript) */
  function element() { var s = document.createElement('span'); s.innerHTML = select(); return s.firstChild; }
  if (typeof document !== 'undefined') document.addEventListener('change', function (e) {
    var t = e.target; if (t && t.classList && t.classList.contains('pc-fond')) regler(t.value);
  });
  /* applique le fond choisi au canvas ; message si le sujet n'a pas ete reconnu (la photo reste telle quelle) */
  function appliquer(canvas) {
    var c = choix();
    if (c === 'aucun') return false;
    var ok = traiter(canvas, c);
    if (!ok) {
      avis('Fond non remplacé : sujet non reconnu (placez le visage au centre, devant un fond uni). Photo gardée telle quelle.');
    }
    return ok;
  }

  if (typeof document !== 'undefined') try { var st = document.createElement('style'); st.textContent = '.pc-fond{font-size:.85rem;padding:4px 6px;border-radius:8px;border:1px solid #cbd5e1;max-width:150px}'; document.head.appendChild(st); } catch (e) { /* hors navigateur */ }
  var api = { COULEURS: COULEURS, segmenter: segmenter, traiter: traiter, choix: choix, regler: regler, select: select, element: element, avis: avis, appliquer: appliquer };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else racine.FondPhoto = api;
})(typeof window !== 'undefined' ? window : this);
