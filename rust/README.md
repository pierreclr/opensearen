# rust

[English](README.en.md)

Le socle logiciel du projet. Aucune bibliothèque externe.

| Brique | Rôle |
|---|---|
| `core` (`float-core`) | La logique de décision du flotteur, sans système ni allocation : phases d'une plongée, contrôle des ordres reçus, programme par défaut sans réseau, alertes, écoute par tranches. `pilot.rs` commande le vérin pour tenir une profondeur. `wire.rs` contient les messages (état, détection, mission) et leur encodage compact en CBOR. C'est le code destiné à la carte. |
| `sim` (`float-sim`) | Le monde virtuel autour de cette logique : profondeur, piles, réseau, serveur. `nc.rs` lit les fichiers de courants de Copernicus, `sea.rs` porte la mer, `drift.rs` y fait dériver un flotteur. |
| `twin` (`float-twin`) | Le jumeau simulé : le code embarqué tourne tel quel, entouré d'un monde simulé seconde par seconde (poussée d'Archimède, frottement de l'eau, vérin et son courant, capteur de pression bruité, piles, GPS, modem, serveur). Les messages échangés sont les vrais octets. Constantes physiques estimées, rien n'est mesuré. |
| `server` (`float-server`) | Le côté réseau : reçoit l'état de chaque flotteur qui remonte, refuse les messages rejoués ou mal formés, déduit la dérive subie, corrige sa carte des courants et répond par la prochaine mission. Un petit serveur HTTP d'essai l'accompagne (`cargo run -p float-server`), sans chiffrement ni signature : pour le développement seulement. |

```sh
cargo test
cargo run --release                                   # cinq scénarios de mission
cargo run --release -- drift surface.nc 30m.nc        # dérive sur courants réels
cargo run --release -p float-twin --bin trace       # une plongée du jumeau simulé, seconde par seconde
```

## Les piles : ce que dit la simulation complète

`cargo run --release -p float-twin --bin budget` fait tourner le jumeau cinq jours par mission et compte l'énergie poste par poste, en Wh par jour :

| Mission répétée | Veille | Écoute | Modem et GPS | Vérin | Total | Autonomie |
|---|---|---|---|---|---|---|
| 15 m, 6 h, écoute 10 min par heure | 0,6 | 1,2 | 0,4 | 1,6 | 3,9 | 47 à 75 jours |
| 15 m, 6 h, écoute continue | 0,6 | 7,2 | 0,6 | 1,6 | 10,0 | 18 à 29 jours |
| 25 m, 6 h, écoute 10 min par heure | 0,6 | 1,2 | 0,4 | 4,1 | 6,4 | 28 à 46 jours |
| 15 m, 6 h, sans écoute | 0,6 | 0 | 0 | 1,6 | 2,3 | 79 à 127 jours |

L'autonomie est donnée pour 18 piles D, entre une hypothèse prudente (190 Wh) et la fiche du fabricant (environ 300 Wh : 14,3 Ah par pile jusqu'à 1,0 V).

Ce que la simulation a appris :

- **Le vérin est le premier ou le deuxième poste**, alors qu'on le comptait pour presque rien. Tenir une profondeur demande de petites corrections toute la durée de la mission.
- **Le pilotage compte plus que les piles.** Une première version, qui corrigeait une fois par seconde, dépensait 17 Wh par jour dans le vérin : dix jours d'autonomie. Cinq corrections plus fines par seconde : 1,6 Wh.
- **La veille n'est pas gratuite** : le régulateur consomme 1 mA en permanence, soit 0,5 Wh par jour sous 21 V.
- **18 piles en une seule série**, et non trois groupes de 6 : voir le cimetière.

Ce qui reste estimé et pèse lourd : le courant réel du vérin, la façon dont la coque rétrécit avec la pression (elle décide de l'effort pour tenir une profondeur), la consommation de la carte en écoute, la capacité réelle des piles sous des appels de courant brefs.

## La flotte : ce que dit la simulation

`cargo run --release -p float-sim -- fleet surface.nc 30m.nc 1000` met à l'eau mille flotteurs depuis sept ports au fil de 2024, sur les courants réels. Le vrai serveur les pilote avec les vrais messages ; chaque flotteur contrôle l'ordre reçu avec la logique de bord, dérive dans la couche choisie et dépense l'énergie mesurée sur le flotteur simulé complet. À mi-piles, le serveur le ramène vers un port ; un bateau sort jusqu'à 30 km.

| Ce que le serveur sait des courants | Repêchés | Échoués | Sortis de la zone | Piles vides en mer |
|---|---|---|---|---|
| Rien : chaque flotteur apprend de sa propre dérive | 50 % | 18 % | 16 % | 17 % |
| Rien, et les dérives sont partagées entre voisins | 48 % | 21 % | 16 % | 14 % |
| Une carte vieille de trois jours, corrigée par la dérive de chacun | 52 % | 20 % | 16 % | 13 % |
| Les courants exacts (plafond, impossible en vrai) | 63 % | 8 % | 17 % | 12 % |

Ce qu'on en retient :

- **Un flotteur sur deux revient**, sans aucune carte des courants : sa propre dérive, mesurée à chaque remontée, suffit à le guider. Une carte vieille de trois jours n'ajoute presque rien.
- **Partager les dérives entre voisins n'aide pas**, contrairement à ce qu'on espérait : plus on partage loin, plus il y a d'échouages (51 % de repêchés en partageant à 5 km, 47 % à 80 km). Près des côtes, le courant change trop vite d'un endroit à l'autre.
- **Mieux connaître les courants éviterait surtout les échouages** : 8 % avec les courants exacts, contre 18 à 21 %.
- **Le réseau passe trois remontées sur quatre**, et la liaison pèse une centaine d'octets par jour et par flotteur, hors son.
- **Une mission dure trois à quatre semaines** avec des plongées à 30 m, qui coûtent cher en vérin.

Réserves : une seule année, une seule zone, dont 16 % des flotteurs sortent ; une maille de 4 km qui voit mal le rivage ; des flotteurs étalés sur 250 jours, donc rarement proches les uns des autres ; un flotteur léger, pas le jumeau complet ; « repêché » suppose qu'un bateau sort à chaque fois.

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

La signature et le chiffrement des messages, la réception des détections et du son côté serveur, la marée et la pose sur le fond, le jumeau complet branché sur le serveur, et la carte elle-même (ESP32-S3, qui demande la chaîne de compilation Rust d'Espressif).
