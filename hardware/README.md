# hardware

[English](README.en.md)

Le flotteur sur le papier : cotes, résistance, masse, coût, énergie. Python 3 simple, sans dépendance.

| Fichier | Ce qu'il dit | Lancer |
|---|---|---|
| `plans.py` | Les cotes de la version 4, la pression d'écrasement de la coque avec et sans anneaux de renfort, l'effort sur le plongeur, les jeux. Écrit `docs/plans.html`. | `python3 hardware/plans.py` |
| `budget.py` | La masse de chaque pièce, le lest nécessaire en eau douce et en mer, la façon dont il flotte. | `python3 hardware/budget.py [piles] [longueur du tube en m] [anneaux]` |
| `cost.py` | Le coût d'un prototype en euros. Chaque ligne est « relevé » (prix lu chez un vendeur, avec la source) ou « estimé » (fourchette posée à la main, à remplacer). | `python3 hardware/cost.py` |
| `mission.py` | Les données produites, le temps d'envoi, l'énergie et l'autonomie par jour, selon le rythme d'écoute et le nombre d'extraits. | `python3 hardware/mission.py [plongées par jour]` |
| `schematic.py` | Le schéma électronique au niveau des modules : écrit le projet KiCad de `electronics/`. Contrôle : `kicad-cli sch erc electronics/opensearen.kicad_sch`. Image : `kicad-cli sch export svg`. | `python3 hardware/schematic.py` |

Toutes les consommations de `mission.py` et les 190 Wh d'énergie utile des piles sont des estimations, pas des mesures. Rien n'a été construit.

**Sécurité :** les essais de pression se font à l'eau, jamais à l'air comprimé. Le PVC éclate en morceaux.
