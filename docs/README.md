# docs

[English](README.en.md)

Le site du projet. HTML, JavaScript et canvas, sans bibliothèque. Ouvrir `index.html` ; ce dossier peut être servi tel quel.

| Fichier | Ce que c'est |
|---|---|
| `index.html` | La page de présentation. Produite par `python3 docs/build.py` à partir des chiffres de `hardware/` : ne pas la modifier à la main. |
| `principle.html` | L'animation du principe : le flotteur change de volume, pas de poids. |
| `twin.html`, `twin.wasm` | Le flotteur simulé : le code embarqué compilé pour le navigateur. Pour régénérer `twin.wasm` : `cargo build --release -p float-twin --lib --target wasm32-unknown-unknown` dans `rust/`, puis copier `rust/target/wasm32-unknown-unknown/release/float_twin.wasm`. Demande un serveur web (`python3 -m http.server`). |
| `model.html`, `model.js` | La maquette 3D, pièce par pièce : ce que fait chaque pièce, de quoi elle est faite, où elle s'achète, ce qui reste à vérifier. |
| `plans.html` | Les plans et les calculs. Produits par `python3 hardware/plans.py`. |
| `figures.py` | Les schémas (boucle de la flotte, échange à chaque remontée) et les pictogrammes de la liste de courses, en SVG. |
| `en.html`, `en.py` | La page en anglais et son texte. Le français de `build.py` fait référence ; `build.py` écrit les deux pages. Un visiteur dont le navigateur n'est pas en français arrive sur la page anglaise ; un lien du menu permet de changer. |
| `i18n.js`, `model.en.js` | L'anglais des pages intégrées (principe, flotteur simulé, maquette), affiché avec `?lang=en`. Le texte français reste dans chaque page ; sa traduction est dans un dictionnaire à côté. |
| `fleet.js` | L'animation de flotte de la page principale. Illustrative : ses courants et ses chiffres sont inventés, et elle le dit. |
| `img/` | Les figures des README. `cut.svg` vient de `hardware/plans.py`. |
