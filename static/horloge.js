/* 3105 : date et heure en haut de l'application (barre du haut), mises a jour chaque seconde, heure de l'appareil. */
(function () {
  var J = ["dim.", "lun.", "mar.", "mer.", "jeu.", "ven.", "sam."];
  var M = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."];
  function d2(n) { return (n < 10 ? "0" : "") + n; }
  function texte() {
    var d = new Date();
    return { date: J[d.getDay()] + " " + d.getDate() + " " + M[d.getMonth()] + " " + d.getFullYear(), heure: d2(d.getHours()) + ":" + d2(d.getMinutes()) + ":" + d2(d.getSeconds()) };
  }
  function init() {
    var barre = document.querySelector(".barre-haut");
    if (!barre || barre.querySelector(".bh-horloge")) return;
    if (!document.getElementById("horloge-style")) {
      var s = document.createElement("style"); s.id = "horloge-style";
      s.textContent = ".bh-horloge{display:flex;flex-direction:column;align-items:flex-end;line-height:1.15;margin-left:auto;font-size:12px;white-space:nowrap;color:inherit;font-variant-numeric:tabular-nums}" +
        ".bh-horloge b{font-size:15px;font-weight:700;letter-spacing:.02em}.bh-horloge + .bh-user{margin-left:14px}" +
        "@media(max-width:600px){.bh-horloge{font-size:10px}.bh-horloge b{font-size:13px}}@media print{.bh-horloge{display:none!important}}";
      document.head.appendChild(s);
    }
    var h = document.createElement("div"); h.className = "bh-horloge"; h.setAttribute("role", "timer"); h.setAttribute("aria-label", "Date et heure");
    h.innerHTML = "<b></b><span></span>";
    var user = barre.querySelector(".bh-user");
    if (user) barre.insertBefore(h, user); else barre.appendChild(h);
    function maj() { var t = texte(); h.firstChild.textContent = t.heure; h.lastChild.textContent = t.date; }
    maj(); setInterval(maj, 1000);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
