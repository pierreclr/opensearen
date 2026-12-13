"use strict";
// Pages intégrées en deux langues. Le texte français est écrit dans la page ; avec ?lang=en, chaque texte est remplacé par sa
// traduction, prise dans le dictionnaire I18N que la page définit avant de charger ce fichier. Un texte sans traduction reste en français.
const EN = new URLSearchParams(location.search).get("lang") === "en";
const t = s => EN && Object.prototype.hasOwnProperty.call(I18N, s) ? I18N[s] : s;
if (EN) {
  document.documentElement.lang = "en"; document.title = t(document.title);
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) { const k = n.nodeValue.trim(); if (k && n.parentNode.nodeName !== "SCRIPT" && t(k) !== k) n.nodeValue = n.nodeValue.replace(k, t(k)); }
}
