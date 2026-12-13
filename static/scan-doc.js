/* Scanner de documents (appareil photo) : photographie une ou plusieurs pages (liste d'élèves, fiche, registre...), améliore l'image
   (couleur, noir et blanc, écriture), produit un PDF, et permet de saisir la liste des noms à côté de la photo pour l'exporter
   en Excel (.xlsx) ou CSV, ou de l'importer dans l'application.   Aucun envoi sur Internet : tout se fait sur l'appareil.
   Conception : Maître Aimé FACHOLA */
(function (global) {
  'use strict';
  if (global.ScanDoc) return;
  var MAX_PAGES = 10, COTE = 1800;
  var conf = { colonnes: ['Nom', 'Prénoms', 'Sexe', 'Date de naissance', 'Classe', 'Matricule'], titre: 'Scanner un document', onImporter: null, libelleImport: 'Importer dans l’application' };
  var etat = null;

  /* ---------- outils : octets, CRC32, ZIP (stockage), PDF, XLSX ---------- */
  var enc = new TextEncoder();
  var TABLE = (function () { var t = [], c, n, k; for (n = 0; n < 256; n++) { c = n; for (k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  function crc32(b) { var c = 0xFFFFFFFF, i; for (i = 0; i < b.length; i++) c = TABLE[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
  function concat(l) { var n = 0, i, o, p = 0; for (i = 0; i < l.length; i++) n += l[i].length; o = new Uint8Array(n); for (i = 0; i < l.length; i++) { o.set(l[i], p); p += l[i].length; } return o; }
  function u16(v) { return [v & 255, (v >>> 8) & 255]; }
  function u32(v) { return [v & 255, (v >>> 8) & 255, (v >>> 16) & 255, (v >>> 24) & 255]; }
  function zip(fichiers) {
    var loc = [], cen = [], off = 0;
    fichiers.forEach(function (f) {
      var nom = enc.encode(f.nom), d = f.data, crc = crc32(d);
      var h = new Uint8Array([0x50, 0x4b, 3, 4].concat(u16(20), u16(0x0800), u16(0), u16(0), u16(0x21), u32(crc), u32(d.length), u32(d.length), u16(nom.length), u16(0)));
      loc.push(h, nom, d);
      cen.push(new Uint8Array([0x50, 0x4b, 1, 2].concat(u16(20), u16(20), u16(0x0800), u16(0), u16(0), u16(0x21), u32(crc), u32(d.length), u32(d.length), u16(nom.length), u16(0), u16(0), u16(0), u16(0), u32(0), u32(off))), nom);
      off += h.length + nom.length + d.length;
    });
    var c = concat(cen), fin = new Uint8Array([0x50, 0x4b, 5, 6].concat(u16(0), u16(0), u16(fichiers.length), u16(fichiers.length), u32(c.length), u32(off), u16(0)));
    return concat(loc.concat([c, fin]));
  }
  function xml(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, ''); }
  function colLettre(i) { var s = ''; i++; while (i > 0) { var m = (i - 1) % 26; s = String.fromCharCode(65 + m) + s; i = Math.floor((i - 1) / 26); } return s; }
  function xlsx(entetes, lignes) {
    var rows = [entetes].concat(lignes).map(function (r, ri) {
      return '<row r="' + (ri + 1) + '">' + r.map(function (v, ci) { return '<c r="' + colLettre(ci) + (ri + 1) + '" t="inlineStr"' + (ri === 0 ? ' s="1"' : '') + '><is><t xml:space="preserve">' + xml(v) + '</t></is></c>'; }).join('') + '</row>';
    }).join('');
    var f = [
      ['[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/></Types>'],
      ['_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'],
      ['xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Liste" sheetId="1" r:id="rId1"/></sheets></workbook>'],
      ['xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>'],
      ['xl/styles.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs></styleSheet>'],
      ['xl/worksheets/sheet1.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><cols><col min="1" max="' + entetes.length + '" width="22" customWidth="1"/></cols><sheetData>' + rows + '</sheetData></worksheet>']
    ].map(function (x) { return { nom: x[0], data: enc.encode(x[1]) }; });
    return zip(f);
  }
  function dataUrlOctets(u) { var b = atob(u.split(',')[1]), o = new Uint8Array(b.length), i; for (i = 0; i < b.length; i++) o[i] = b.charCodeAt(i); return o; }
  function pdf(pages) {   // pages : [{jpeg:Uint8Array, w, h}]  -> PDF A4, une image par page
    var parts = [], pos = 0, offs = [], nb = pages.length;
    function ecrire(x) { var b = typeof x === 'string' ? enc.encode(x) : x; parts.push(b); pos += b.length; }
    function obj(n, corps) { offs[n] = pos; ecrire(n + ' 0 obj\n'); ecrire(corps); ecrire('\nendobj\n'); }
    ecrire('%PDF-1.4\n%\xE2\xE3\xCF\xD3\n');
    var kids = pages.map(function (_, i) { return (3 + i * 3) + ' 0 R'; }).join(' ');
    obj(1, '<< /Type /Catalog /Pages 2 0 R >>');
    obj(2, '<< /Type /Pages /Kids [' + kids + '] /Count ' + nb + ' >>');
    pages.forEach(function (p, i) {
      var n = 3 + i * 3, W = 595, H = 842, m = 20, s = Math.min((W - 2 * m) / p.w, (H - 2 * m) / p.h), w = p.w * s, h = p.h * s, x = (W - w) / 2, y = (H - h) / 2;
      obj(n, '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ' + W + ' ' + H + '] /Resources << /XObject << /Im' + i + ' ' + (n + 2) + ' 0 R >> >> /Contents ' + (n + 1) + ' 0 R >>');
      var c = 'q ' + w.toFixed(2) + ' 0 0 ' + h.toFixed(2) + ' ' + x.toFixed(2) + ' ' + y.toFixed(2) + ' cm /Im' + i + ' Do Q';
      obj(n + 1, '<< /Length ' + c.length + ' >>\nstream\n' + c + '\nendstream');
      offs[n + 2] = pos; ecrire((n + 2) + ' 0 obj\n'); ecrire('<< /Type /XObject /Subtype /Image /Width ' + p.w + ' /Height ' + p.h + ' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ' + p.jpeg.length + ' >>\nstream\n'); ecrire(p.jpeg); ecrire('\nendstream\nendobj\n');
    });
    var total = 3 + nb * 3, xref = pos, i, ligne = 'xref\n0 ' + total + '\n0000000000 65535 f \n';
    for (i = 1; i < total; i++) ligne += ('0000000000' + offs[i]).slice(-10) + ' 00000 n \n';
    ecrire(ligne + 'trailer\n<< /Size ' + total + ' /Root 1 0 R >>\nstartxref\n' + xref + '\n%%EOF');
    return concat(parts);
  }
  function telecharger(octets, nom, type) {
    var u = URL.createObjectURL(new Blob([octets], { type: type })), a = document.createElement('a');
    a.href = u; a.download = nom; document.body.appendChild(a); a.click();
    setTimeout(function () { a.remove(); URL.revokeObjectURL(u); }, 4000);
  }

  /* ---------- images : redimensionnement et filtres ---------- */
  function filtrer(src, mode) {
    var c = document.createElement('canvas'); c.width = src.width; c.height = src.height;
    var g = c.getContext('2d'); g.drawImage(src, 0, 0);
    if (mode === 'couleur') return c;
    var im = g.getImageData(0, 0, c.width, c.height), d = im.data, n = d.length / 4, i, gris = new Uint8Array(n), h = new Array(256).fill(0);
    for (i = 0; i < n; i++) { var v = Math.round(0.299 * d[4 * i] + 0.587 * d[4 * i + 1] + 0.114 * d[4 * i + 2]); gris[i] = v; h[v]++; }
    var lo = 0, hi = 255, cumul = 0, bas = n * 0.01, haut = n * 0.99;
    for (i = 0; i < 256; i++) { cumul += h[i]; if (cumul >= bas) { lo = i; break; } }
    cumul = 0; for (i = 0; i < 256; i++) { cumul += h[i]; if (cumul >= haut) { hi = i; break; } }
    if (hi <= lo) { lo = 0; hi = 255; }
    var seuil = -1;
    if (mode === 'ecriture') {   // Otsu : fond blanc, écriture noire
      var tot = n, somme = 0, sb = 0, wb = 0, mx = 0, t;
      for (t = 0; t < 256; t++) somme += t * h[t];
      for (t = 0; t < 256; t++) { wb += h[t]; if (!wb) continue; var wf = tot - wb; if (!wf) break; sb += t * h[t]; var mb = sb / wb, mf = (somme - sb) / wf, ec = wb * wf * (mb - mf) * (mb - mf); if (ec > mx) { mx = ec; seuil = t; } }
    }
    for (i = 0; i < n; i++) {
      var x = (gris[i] - lo) * 255 / (hi - lo); x = x < 0 ? 0 : x > 255 ? 255 : x;
      if (seuil >= 0) x = gris[i] > seuil ? 255 : 0;
      d[4 * i] = d[4 * i + 1] = d[4 * i + 2] = x;
    }
    g.putImageData(im, 0, 0); return c;
  }
  function depuisSource(el) {
    var w = el.videoWidth || el.naturalWidth || el.width, h = el.videoHeight || el.naturalHeight || el.height, s = Math.min(1, COTE / Math.max(w, h));
    var c = document.createElement('canvas'); c.width = Math.round(w * s); c.height = Math.round(h * s);
    c.getContext('2d').drawImage(el, 0, 0, c.width, c.height); return c;
  }

  /* ---------- interface ---------- */
  var css = 'position:fixed;inset:0;z-index:100001;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;padding:8px;font:14px system-ui,sans-serif';
  var bs = 'padding:8px 12px;border:1px solid #98a2b3;border-radius:8px;background:#fff;color:#1d2939;cursor:pointer;font-size:14px';
  var bp = 'padding:8px 12px;border:0;border-radius:8px;background:#1F4E79;color:#fff;cursor:pointer;font-size:14px';
  function el(tag, style, html) { var e = document.createElement(tag); if (style) e.style.cssText = style; if (html != null) e.innerHTML = html; return e; }
  function arreterCamera() { if (etat && etat.flux) { etat.flux.getTracks().forEach(function (t) { t.stop(); }); etat.flux = null; } }
  function fermer() { arreterCamera(); if (etat && etat.ov) etat.ov.remove(); etat = null; }
  function dateIso() { var d = new Date(), p = function (n) { return ('0' + n).slice(-2); }; return d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()); }

  function ouvrir(options) {
    if (etat) return;
    if (options) Object.keys(options).forEach(function (k) { conf[k] = options[k]; });
    etat = { pages: [], filtre: 'ecriture', cur: 0, lignes: [], onglet: 'photos', facing: 'environment', flux: null };
    for (var i = 0; i < 10; i++) etat.lignes.push(conf.colonnes.map(function () { return ''; }));
    var ov = el('div', css), box = el('div', 'background:#fff;color:#1d2939;border-radius:12px;width:100%;max-width:900px;max-height:96vh;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 12px 48px rgba(0,0,0,.45)');
    etat.ov = ov; ov.appendChild(box); document.body.appendChild(ov);
    ov.addEventListener('mousedown', function (e) { if (e.target === ov && !etat.pages.length) fermer(); });
    dessiner();
  }

  function dessiner() {
    var box = etat.ov.firstChild; box.innerHTML = '';
    var tete = el('div', 'padding:12px 16px;border-bottom:1px solid #e4e7ec;display:flex;justify-content:space-between;align-items:center;gap:8px', '<b style="font-size:16px">' + xml(conf.titre) + '</b>');
    var x = el('button', 'border:0;background:none;font-size:20px;cursor:pointer;color:#1d2939', 'X'); x.type = 'button'; x.setAttribute('aria-label', 'Fermer');
    x.onclick = function () { if (!etat.pages.length && !etat.lignes.some(function (l) { return l.some(Boolean); }) || confirm('Fermer le scanner ? Les photos et la liste non exportées seront perdues.')) fermer(); };
    tete.appendChild(x); box.appendChild(tete);
    var tabs = el('div', 'display:flex;gap:6px;padding:8px 16px;border-bottom:1px solid #e4e7ec');
    [['photos', 'Photos (' + etat.pages.length + ')'], ['liste', 'Liste des noms']].forEach(function (t) {
      var b = el('button', (t[0] === etat.onglet ? bp : bs), t[1]); b.type = 'button'; b.setAttribute('data-onglet', t[0]);
      b.onclick = function () { lireListe(); etat.onglet = t[0]; if (t[0] !== 'photos') arreterCamera(); dessiner(); }; tabs.appendChild(b);
    });
    box.appendChild(tabs);
    var corps = el('div', 'padding:12px 16px;overflow:auto;flex:1'); box.appendChild(corps);
    if (etat.onglet === 'photos') ongletPhotos(corps); else ongletListe(corps);
  }

  function ongletPhotos(corps) {
    var video = el('video', 'width:100%;max-height:46vh;background:#000;border-radius:8px;object-fit:contain;display:none'); video.setAttribute('playsinline', ''); video.muted = true;
    var msg = el('div', 'color:#667085;font-size:13px;margin:4px 0', 'Placez le document bien à plat, dans une bonne lumière, puis appuyez sur « Prendre la photo » (jusqu’à ' + MAX_PAGES + ' pages).');
    var barre = el('div', 'display:flex;flex-wrap:wrap;gap:8px;margin:8px 0');
    var bCam = el('button', bp, 'Ouvrir la caméra'), bPhoto = el('button', bp, 'Prendre la photo'), bChg = el('button', bs, 'Changer de caméra');
    var fi = el('input'); fi.type = 'file'; fi.accept = 'image/*'; fi.multiple = true; fi.style.display = 'none'; fi.setAttribute('capture', 'environment');
    var fi2 = el('input'); fi2.type = 'file'; fi2.accept = 'image/*'; fi2.multiple = true; fi2.style.display = 'none';
    var bFich = el('button', bs, 'Choisir des images'); [bCam, bPhoto, bChg, bFich].forEach(function (b) { b.type = 'button'; });
    bPhoto.style.display = bChg.style.display = 'none';
    barre.appendChild(bCam); barre.appendChild(bPhoto); barre.appendChild(bChg); barre.appendChild(bFich); barre.appendChild(fi); barre.appendChild(fi2);
    corps.appendChild(msg); corps.appendChild(barre); corps.appendChild(video);

    function demarrer() {
      arreterCamera();
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { msg.textContent = 'Caméra indisponible sur cet appareil : choisissez ou prenez une photo avec « Choisir des images ».'; return; }
      navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: etat.facing }, width: { ideal: 1920 } }, audio: false }).then(function (f) {
        etat.flux = f; video.srcObject = f; video.style.display = 'block'; video.play(); bPhoto.style.display = bChg.style.display = ''; bCam.style.display = 'none';
      }).catch(function () { msg.textContent = 'Impossible d’ouvrir la caméra (autorisation refusée ?). Utilisez « Choisir des images ».'; });
    }
    bCam.onclick = demarrer;
    bChg.onclick = function () { etat.facing = etat.facing === 'environment' ? 'user' : 'environment'; demarrer(); };
    bPhoto.onclick = function () { if (!video.videoWidth) return; ajouter(depuisSource(video)); };
    bFich.onclick = function () { fi2.click(); };
    function lireFichiers(e) {
      var fs = Array.prototype.slice.call(e.target.files || []); e.target.value = '';
      fs.slice(0, MAX_PAGES - etat.pages.length).reduce(function (p, f) {
        return p.then(function () { return new Promise(function (ok) { var im = new Image(); im.onload = function () { ajouter(depuisSource(im), true); URL.revokeObjectURL(im.src); ok(); }; im.onerror = ok; im.src = URL.createObjectURL(f); }); });
      }, Promise.resolve()).then(function () { dessiner(); });
    }
    fi.onchange = lireFichiers; fi2.onchange = lireFichiers;
    function ajouter(canvas, silencieux) {
      if (etat.pages.length >= MAX_PAGES) { msg.textContent = 'Maximum ' + MAX_PAGES + ' pages.'; return; }
      etat.pages.push({ src: canvas, filtre: etat.filtre }); etat.cur = etat.pages.length - 1;
      if (!silencieux) { var v = video, flux = etat.flux; majVignettes(); msg.textContent = 'Page ' + etat.pages.length + ' ajoutée. Reprenez une photo pour la page suivante.'; void v; void flux; }
    }

    // pages, filtres, actions
    var zone = el('div'); corps.appendChild(zone);
    function majVignettes() { zone.innerHTML = ''; rendrePages(zone, function () { majVignettes(); majTete(); }); }
    function majTete() { var b = etat.ov.querySelector('[data-onglet="photos"]'); if (b) b.textContent = 'Photos (' + etat.pages.length + ')'; }
    majVignettes();
    if (etat.flux === null && etat.pages.length === 0) { /* la caméra s'ouvre à la demande (autorisation du navigateur) */ }
  }

  function rendrePages(zone, rafraichir) {
    if (!etat.pages.length) return;
    var fil = el('div', 'display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:8px 0', '<span style="color:#667085">Amélioration :</span>');
    [['couleur', 'Couleur'], ['nb', 'Noir et blanc'], ['ecriture', 'Écriture (texte net)']].forEach(function (f) {
      var b = el('button', (etat.pages[etat.cur].filtre === f[0] ? bp : bs), f[1]); b.type = 'button'; b.setAttribute('data-filtre', f[0]);
      b.onclick = function () { etat.pages[etat.cur].filtre = f[0]; etat.filtre = f[0]; rafraichir(); }; fil.appendChild(b);
    });
    zone.appendChild(fil);
    var cv = filtrer(etat.pages[etat.cur].src, etat.pages[etat.cur].filtre); cv.style.cssText = 'max-width:100%;max-height:50vh;border:1px solid #d0d5dd;border-radius:6px;display:block;margin:6px auto'; cv.id = 'scan-apercu'; zone.appendChild(cv);
    var mini = el('div', 'display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;justify-content:center');
    etat.pages.forEach(function (p, i) {
      var c = depuisSource(p.src); c.style.cssText = 'height:70px;border-radius:4px;cursor:pointer;border:3px solid ' + (i === etat.cur ? '#1F4E79' : 'transparent'); c.onclick = function () { etat.cur = i; rafraichir(); }; mini.appendChild(c);
    });
    zone.appendChild(mini);
    var act = el('div', 'display:flex;gap:8px;flex-wrap:wrap;justify-content:center');
    var bSup = el('button', bs, 'Supprimer cette page'), bPdf = el('button', bp, 'Télécharger le PDF (' + etat.pages.length + ' page' + (etat.pages.length > 1 ? 's' : '') + ')'); bSup.type = bPdf.type = 'button'; bPdf.setAttribute('data-act', 'pdf');
    bSup.onclick = function () { etat.pages.splice(etat.cur, 1); etat.cur = Math.max(0, etat.cur - 1); rafraichir(); };
    bPdf.onclick = function () { exporterPdf(); };
    act.appendChild(bSup); act.appendChild(bPdf); zone.appendChild(act);
  }

  function exporterPdf() {
    var pages = etat.pages.map(function (p) { var c = filtrer(p.src, p.filtre); return { jpeg: dataUrlOctets(c.toDataURL('image/jpeg', 0.85)), w: c.width, h: c.height }; });
    telecharger(pdf(pages), 'scan-' + dateIso() + '.pdf', 'application/pdf');
  }

  function lireListe() {
    var g = etat.ov.querySelector('[data-grille]'); if (!g) return;
    etat.lignes = Array.prototype.map.call(g.querySelectorAll('tr[data-l]'), function (tr) { return Array.prototype.map.call(tr.querySelectorAll('input'), function (i) { return i.value.trim(); }); });
  }
  function ongletListe(corps) {
    if (etat.pages.length) {
      var cv = filtrer(etat.pages[etat.cur].src, etat.pages[etat.cur].filtre); cv.style.cssText = 'max-width:100%;max-height:30vh;border:1px solid #d0d5dd;border-radius:6px;display:block;margin:0 auto 8px'; corps.appendChild(cv);
    }
    corps.appendChild(el('div', 'color:#667085;font-size:13px;margin:4px 0', 'Tapez les noms en regardant la photo. Vous pouvez aussi <b>coller une liste</b> (un élève par ligne, colonnes séparées par une tabulation ou un point-virgule).'));
    var coller = el('textarea', 'width:100%;box-sizing:border-box;min-height:54px;border:1px solid #98a2b3;border-radius:8px;padding:6px;font:inherit'); coller.placeholder = 'Coller ici une liste…'; coller.setAttribute('data-coller', '1');
    var bAj = el('button', bs, '+ Ajouter la liste collée'); bAj.type = 'button';
    bAj.onclick = function () {
      lireListe(); var vides = etat.lignes.filter(function (l) { return l.some(Boolean); });
      coller.value.split(/\r?\n/).forEach(function (ln) { if (!ln.trim()) return; var p = ln.split(/\t|;/).map(function (s) { return s.trim(); }); vides.push(conf.colonnes.map(function (_, i) { return p[i] || ''; })); });
      etat.lignes = vides; dessiner();
    };
    corps.appendChild(coller); corps.appendChild(bAj);
    var tw = el('div', 'overflow:auto;margin:8px 0;max-height:40vh;border:1px solid #e4e7ec;border-radius:8px'), t = el('table', 'border-collapse:collapse;width:100%'); t.setAttribute('data-grille', '1');
    t.innerHTML = '<thead><tr><th style="background:#eef2f6;padding:4px 6px;position:sticky;top:0">N°</th>' + conf.colonnes.map(function (c) { return '<th style="background:#eef2f6;padding:4px 6px;position:sticky;top:0;text-align:left">' + xml(c) + '</th>'; }).join('') + '</tr></thead>';
    var tb = el('tbody');
    etat.lignes.forEach(function (l, ri) {
      var tr = el('tr'); tr.setAttribute('data-l', ri); tr.appendChild(el('td', 'padding:2px 6px;color:#667085', String(ri + 1)));
      conf.colonnes.forEach(function (_, ci) { var td = el('td', 'padding:1px'), i = el('input', 'width:100%;box-sizing:border-box;border:1px solid #d0d5dd;border-radius:4px;padding:5px;font:inherit;min-width:90px'); i.value = l[ci] || ''; td.appendChild(i); tr.appendChild(td); });
      tb.appendChild(tr);
    });
    t.appendChild(tb); tw.appendChild(t); corps.appendChild(tw);
    var act = el('div', 'display:flex;gap:8px;flex-wrap:wrap');
    var b10 = el('button', bs, '+ 10 lignes'), bX = el('button', bp, 'Excel (.xlsx)'), bC = el('button', bs, 'CSV'); b10.type = bX.type = bC.type = 'button'; bX.setAttribute('data-act', 'xlsx');
    b10.onclick = function () { lireListe(); for (var i = 0; i < 10; i++) etat.lignes.push(conf.colonnes.map(function () { return ''; })); dessiner(); };
    function pleines() { lireListe(); return etat.lignes.filter(function (l) { return l.some(Boolean); }); }
    bX.onclick = function () { var p = pleines(); if (!p.length) { alert('La liste est vide.'); return; } telecharger(xlsx(conf.colonnes, p), 'liste-' + dateIso() + '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'); };
    bC.onclick = function () { var p = pleines(); if (!p.length) { alert('La liste est vide.'); return; } var q = function (v) { return '"' + String(v).replace(/"/g, '""') + '"'; }; telecharger(enc.encode('﻿' + [conf.colonnes].concat(p).map(function (r) { return r.map(q).join(';'); }).join('\r\n')), 'liste-' + dateIso() + '.csv', 'text/csv;charset=utf-8'); };
    act.appendChild(b10); act.appendChild(bX); act.appendChild(bC);
    if (typeof conf.onImporter === 'function') {
      var bI = el('button', 'padding:8px 12px;border:0;border-radius:8px;background:#1B7F3B;color:#fff;cursor:pointer;font-size:14px', '' + xml(conf.libelleImport)); bI.type = 'button'; bI.setAttribute('data-act', 'importer');
      bI.onclick = function () { var p = pleines(); if (!p.length) { alert('La liste est vide.'); return; } if (!confirm('Importer ' + p.length + ' ligne(s) ?')) return; try { conf.onImporter(p.map(function (l) { var o = {}; conf.colonnes.forEach(function (c, i) { o[c] = l[i]; }); return o; })); fermer(); } catch (e) { alert('Import impossible : ' + e.message); } };
      act.appendChild(bI);
    }
    corps.appendChild(act);
  }

  /* ---------- bouton flottant ---------- */
  function bouton() {
    if (document.getElementById('scandoc-fab')) return;
    var st = document.createElement('style'); st.textContent = '@media print{#scandoc-fab{display:none!important}}'; document.head.appendChild(st);
    var b = document.createElement('button'); b.id = 'scandoc-fab'; b.type = 'button'; b.title = 'Scanner un document (appareil photo)'; b.setAttribute('aria-label', 'Scanner un document');
    b.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg>'; b.style.cssText = 'position:fixed;right:14px;bottom:76px;z-index:9999;width:48px;height:48px;border-radius:50%;border:0;background:#1F4E79;color:#fff;display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer;box-shadow:0 4px 14px rgba(0,0,0,.35)';
    b.onclick = function () { ouvrir(); }; document.body.appendChild(b);
  }
  global.ScanDoc = { ouvrir: ouvrir, configurer: function (o) { Object.keys(o || {}).forEach(function (k) { conf[k] = o[k]; }); }, xlsx: xlsx, pdf: pdf, fermer: fermer };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', bouton); else bouton();
})(window);
