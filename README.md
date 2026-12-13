# OpenSearen

**Un flotteur open source que chacun peut construire, pour écouter la mer et la mesurer.** · [English](README.en.md)

Un tube de plomberie, un vérin électrique, des piles du commerce et un hydrophone. Il ne sait pas se diriger : il ne fait que monter et descendre. Il plonge, écoute et mesure, puis remonte dire où il est et envoyer ce qu'il a entendu.

> **État : en conception.** Rien n'a encore été acheté, construit ni mis à l'eau. Tout ce qui est ici est fait de plans, de calculs et de simulation. Les chiffres marqués *estimé* n'ont pas été mesurés.

![Une plongée, de la surface à la surface](docs/img/cycle.svg)

**Le site du projet : https://pierreclr.github.io/opensearen/** ([en anglais](https://pierreclr.github.io/opensearen/en.html))

## Pourquoi

Les océanographes ont des milliers de flotteurs au large, faits pour plonger à 2 000 m. Ils ne travaillent pas dans les petits fonds près des côtes. Il existe quelques flotteurs à bas coût, presque tous pour la température et le sel, construits à l'unité dans des laboratoires. Nous n'en avons trouvé aucun qui écoute, ni aucun pensé pour être construit en nombre et mené en flotte.

Le but : **écouter et mesurer la mer, en commençant par les côtes, avec des flotteurs assez simples pour être construits, mis à l'eau et relancés par un lycée, un club de voile ou un curieux — et faire de ce qu'ils enregistrent une archive ouverte de sons bruts.**

## Comment ça marche

| | |
|---|---|
| <img src="docs/img/cut.svg" width="420" alt="Coupe du flotteur, version 4"> | **Il ne change jamais de poids ; il change de volume.** Un tube de 32 mm coulisse à travers le fond de la coque. Sorti : plus de volume, le flotteur monte. Rentré : moins de volume, il coule.<br><br>**Coque :** tube PVC pression de 110 mm, raccords collés, une union vissée à la main pour l'ouvrir.<br>**Énergie :** 18 piles alcalines D en série, qui servent aussi de lest.<br>**Cerveau :** une carte ESP32 avec modem mobile et GPS.<br>**Oreilles :** un hydrophone suspendu sous le tube coulissant.<br><br>Environ 1,3 m de haut, 12 kg, 30 m de profondeur de travail. Coût des pièces : 517 à 708 € (347 à 378 € relevés chez des vendeurs, le reste estimé). |

## Une flotte, pas un flotteur

Un flotteur seul raconte une petite histoire. La valeur est dans des flotteurs identiques, nombreux, mis à l'eau par des gens différents, qui partagent leurs données.

```mermaid
flowchart LR
    F["Flotteur<br/>float-core (Rust)"] -- "état, profils, détections, extraits sonores" --> S["Serveur<br/>carte des courants, planificateur"]
    S -- "prochaine mission : profondeur, durée, écoute" --> F
    S --> M["Carte et archive ouvertes"]
    P["Des gens<br/>lycées, clubs de voile, navires de recherche"] -- "construisent, lancent, repêchent, relancent" --> F
    S -- "ce flotteur est à repêcher près de chez vous" --> P
```

Sans moteur, un flotteur peut quand même choisir sa profondeur, et les courants changent avec la profondeur. Sur les courants réels de 2024 en Méditerranée nord-occidentale, la surface et la couche à 30 m diffèrent de 7 cm/s en moyenne, soit environ 6 km par jour de marge. En simulation, cela suffit pour qu'un flotteur en fin de piles rejoigne un point de collecte environ 4 fois sur 10, quand le serveur corrige sa route avec la dérive que le flotteur vient de mesurer (voir [`rust/`](rust/README.md)). Ce chiffre a de sérieuses réserves, détaillées là-bas.

## Ce que contient ce dépôt

| Dossier | Contenu |
|---|---|
| [`docs/`](docs/) | Le site du projet : animation du principe, maquette 3D démontable, plans, animation de flotte. Ouvrir `docs/index.html`, ou voir le site en ligne. |
| [`hardware/`](hardware/) | Cotes, tenue de la coque, masse et équilibre, coût pièce par pièce, bilan quotidien d'énergie et de données. Python simple, sans dépendance. |
| [`rust/`](rust/) | `float-core` : la logique de décision du flotteur et ses messages, le même code à bord et en simulation. `float-twin` : le flotteur simulé complet. `float-server` : le serveur de la flotte. `float-sim` : la flotte sur courants réels. Aucune bibliothèque externe. |
| [`GRAVEYARD.md`](GRAVEYARD.md) | Le cimetière : les idées essayées ou envisagées puis écartées, et pourquoi. **À lire avant de proposer un changement.** |

## Essayer

```sh
python3 hardware/cost.py        # coût d'un prototype, pièce par pièce
python3 hardware/budget.py      # masse, lest, flottaison
python3 hardware/mission.py     # données et énergie par jour, autonomie
python3 docs/build.py           # régénère le site, puis ouvrir docs/index.html

cd rust
cargo test                      # la logique du flotteur et ses messages
cargo run --release             # cinq scénarios de mission
cargo run --release -- drift surface.nc 30m.nc   # dérive sur courants réels (voir rust/README.md)
```

## Les questions ouvertes

Le projet est à l'état d'embryon. Rien de ceci n'est résolu, et toute aide là-dessus est exactement ce qu'il nous faut :

- Le joint tient-il quand le tube coulisse ? C'est un raccord fait pour un tube immobile. C'est le pari technique du projet.
- Jusqu'à quelle profondeur tient un hydrophone à 80 €, et trace-t-il bien les sifflements de dauphins ?
- Combien de temps durent vraiment les piles ? D'après la simulation : 47 à 75 jours en écoutant dix minutes par heure, trois à quatre semaines en continu (voir [`rust/`](rust/README.md)).
- Combien de flotteurs reviennent ? En simulation, un tiers ou plus s'échouent.
- A-t-on le droit de laisser dériver un flotteur, et où ?

La liste complète, avec ce qu'on sait et comment on le saura, est sur le site.

## Qui il faut

Personne n'y arrivera seul. Il faut des lycées pour construire et tester, des piscines pour les premiers essais, des marins pour mettre à l'eau et repêcher, des chercheurs pour dire ce qui mérite d'être mesuré, et des gens qui écrivent du logiciel. Si c'est vous, ouvrez un ticket.

## Données et licence

Le code, les plans et les documents sont sous [licence MIT](LICENSE). Les simulations de dérive utilisent la réanalyse physique de la Méditerranée du service Copernicus Marine de l'Union européenne (doi:10.48670/mds-00375) ; les fichiers de données ne sont pas dans ce dépôt.
