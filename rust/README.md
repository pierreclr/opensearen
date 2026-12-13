# rust

[English](README.en.md)

Le socle logiciel du projet. Aucune bibliothèque externe.

| Brique | Rôle |
|---|---|
| `core` (`float-core`) | La logique de décision du flotteur, sans système ni allocation : phases d'une plongée, contrôle des ordres reçus, programme par défaut sans réseau, alertes, écoute par tranches. `pilot.rs` commande le vérin pour tenir une profondeur. `wire.rs` contient les messages (état, détection, mission) et leur encodage compact en CBOR. C'est le code destiné à la carte. |
| `sim` (`float-sim`) | Le monde virtuel autour de cette logique : profondeur, piles, réseau, serveur. `nc.rs` lit les fichiers de courants de Copernicus, `sea.rs` porte la mer, `drift.rs` y fait dériver un flotteur. |
| `twin` (`float-twin`) | Le jumeau simulé : le code embarqué tourne tel quel, entouré d'un monde simulé seconde par seconde (poussée d'Archimède, frottement de l'eau, vérin et son courant, capteur de pression bruité, piles, GPS, modem, serveur). Les messages échangés sont les vrais octets. Constantes physiques estimées, rien n'est mesuré. |

```sh
cargo test
cargo run --release                                   # cinq scénarios de mission
cargo run --release -- drift surface.nc 30m.nc        # dérive sur courants réels
cargo run --release -p float-twin --bin trace       # une plongée du jumeau simulé, seconde par seconde
```

## Les courants réels

`drift` demande deux fichiers du service Copernicus Marine, produit *Mediterranean Sea Physics Reanalysis* (doi:10.48670/mds-00375), jeu *Currents, daily* : un à 1 m de profondeur, un à 30 m, même zone et même période. Il faut un compte, gratuit ; les fichiers ne sont pas dans ce dépôt. Nous avons pris 41 à 44,5 °N, 2,5 à 10 °E, l'année 2024.

`nc.rs` est un lecteur minimal pour ce type de fichier précisément (tableaux de flottants contigus, non compressés). Il refuse tout le reste plutôt que de le lire de travers.

## Ce que dit l'expérience de dérive, et ce qu'elle ne dit pas

133 mises à l'eau par cas, missions de 82 jours, 16 ports de collecte, bateaux prêts à sortir à 30 km :

| Ce que le serveur sait | Flotteurs qui rejoignent un point de collecte |
|---|---|
| Les courants exacts (impossible en vrai) | 59 % |
| Une carte vieille de trois jours, non corrigée | 8 % |
| Cette carte, corrigée à chaque remontée par la dérive mesurée | 40 % |
| Aucune carte, seulement la dérive mesurée | 41 % |
| Pour mémoire : sans chercher à rentrer | 16 % |

Réserves :

- Une seule année, une seule zone.
- 27 à 66 % des flotteurs s'échouent selon les cas. La maille de 4 km voit mal le bord de mer : une partie vient du modèle.
- 12 à 31 % sortent de la zone téléchargée ; leur sort est inconnu.
- La « carte vieille de trois jours » remplace grossièrement une vraie prévision, et son 8 % est étonnamment bas : à revérifier.
- L'autonomie de 82 jours est une estimation.

## Ce qui manque

La signature des messages, le serveur et son planificateur, une flotte entière qui corrige une carte commune, la marée et la pose sur le fond, et la carte elle-même (ESP32-S3, qui demande la chaîne de compilation Rust d'Espressif).
