# docs

[English](README.en.md)

Le site du projet. HTML, JavaScript et canvas, sans bibliothèque. Ouvrir `index.html` ; ce dossier peut être servi tel quel.

| Fichier | Ce que c'est |
|---|---|
| `index.html` | La page de présentation. Produite par `python3 docs/build.py` à partir des chiffres de `hardware/` : ne pas la modifier à la main. |
| `principle.html` | L'animation du principe : le flotteur change de volume, pas de poids. |
| `look.html` | Le flotteur vu de l'extérieur : des tubes et des raccords de plomberie. |
| `model.html`, `model.js` | La maquette 3D, pièce par pièce : ce que fait chaque pièce, de quoi elle est faite, où elle s'achète, ce qui reste à vérifier. |
| `plans.html` | Les plans et les calculs. Produits par `python3 hardware/plans.py`. |
| `fleet.js` | L'animation de flotte de la page principale. Illustrative : ses courants et ses chiffres sont inventés, et elle le dit. |
| `img/` | Les figures des README. `cut.svg` vient de `hardware/plans.py`. |
