# Le cimetière

Les idées essayées ou envisagées, puis écartées, avec la raison. Avant de proposer un changement, regardez s'il n'est pas déjà ici. Une idée enterrée peut ressortir : dites alors ce qui a changé depuis. · [English](GRAVEYARD.en.md)

## Faire varier la flottabilité

| Idée | Pourquoi elle a été écartée |
|---|---|
| Deux seringues de 60 ml poussées par un moteur pas à pas et une vis (premier jet) | Beaucoup de petites pièces à fabriquer et à aligner, peu de volume, et de l'eau qui entre dans la coque à chaque plongée. |
| Couvercle boulonné, piston à joint dans un cylindre (version 1) | Un joint de piston à fabriquer, un couvercle à percer et à boulonner : trop de bricolage et trop de fuites possibles. |
| Cylindre de 32 sorti par le bas, liquide poussé vers une vessie extérieure, chaussettes en chambre à air (version 2) | La vessie et ses protections sont des pièces souples à fabriquer, fragiles en mer, et le circuit de liquide ajoute des raccords. |
| Vérin du commerce poussant un piston au contact de l'eau (version 3) | Il fallait encore un piston et son joint. Le tube plongeur les supprime : c'est le tube lui-même qui déplace l'eau. |
| Tube ouvert en bas, plein d'air | L'air piégé se comprime avec la profondeur : le volume change tout seul et le flotteur devient instable. |
| Tube plongeur creux et fermé par un bouchon | S'il prend l'eau, le flotteur s'alourdit sans qu'on le sache. Rempli, il n'a plus de vide à noyer, et il devient le porte-capteurs. |
| Propulsion, hélice, gouvernail | Principe de départ : le flotteur ne sait que monter et descendre. Tout le reste coûte de l'énergie, des traversées de coque et des pannes. |

## La coque

| Idée | Pourquoi elle a été écartée |
|---|---|
| Coque de 90 mm | Le vérin du commerce n'y rentre pas avec les piles. L'union démontable de 90 n'existe en outre qu'en classe 10 chez le fournisseur consulté. |
| Double coque de 110 dans un tube de 140, résine entre les deux | Environ 9 kg de coque pour tenir plus de 400 bars : très au-delà du besoin. Des anneaux collés tous les 18 cm suffisent pour 80 m. Gardée en réserve pour de grandes profondeurs. |
| Deuxième ouverture vissée en bas, pour changer les piles | Chaque fermeture démontable est une fuite possible. On vise un chargement par le haut, par la seule ouverture existante. |
| Essai de pression à l'air comprimé | Dangereux sur du PVC, qui éclate en morceaux. Les essais se font à l'eau. |

## L'énergie

| Idée | Pourquoi elle a été écartée |
|---|---|
| Batteries au lithium, rechargeables | Il faut un chargeur, une électronique de protection, et leur transport est réglementé. Des piles alcalines D s'achètent partout et se changent sur un quai. |
| Panneau solaire | Le flotteur passe l'essentiel de son temps sous l'eau, et un panneau est une pièce de plus hors de la coque. |
| Trois groupes de 6 piles, utilisés l'un après l'autre | Un groupe de 6 descend sous 6,5 V, le minimum de la commande du vérin, bien avant d'être vide : on ne tirerait qu'une fraction de l'énergie. Les 18 piles en une seule série restent au-dessus jusqu'au bout, et la carte de commutation disparaît. |
| 24 piles | Le vérin occupe une partie de la section : il reste la place pour 18. |

## L'écoute et les capteurs

| Idée | Pourquoi elle a été écartée |
|---|---|
| Hydrophone fait d'une simple pastille piézo dans la résine, comme seul micro | L'écoute est la raison d'être du projet : on part d'un hydrophone du commerce. Le fait maison reste une piste pour plus tard, des publications en décrivent. |
| Géophone, microphone à l'intérieur de la coque | Ils n'apportaient rien que l'hydrophone ne donne mieux. |
| Hydrophone en sortie XLR | Ces versions demandent en général 48 V, pénibles à produire sur piles. |
| Se servir de l'antenne GPS ou radio comme d'un radar sous l'eau | Les ondes radio ne traversent pas l'eau de mer. Sous l'eau, on n'a que le son. |
| Estimer la position sous l'eau avec une centrale inertielle | Le flotteur est porté par l'eau : il ne ressent aucune accélération à mesurer, et ce calcul dérive de kilomètres en quelques minutes. On interpole entre deux points GPS. |
| Mesurer le pH ou l'oxygène | Les capteurs bon marché dérivent, les bons coûtent plus que tout le flotteur. |

## Les données et le logiciel

| Idée | Pourquoi elle a été écartée |
|---|---|
| Envoyer tout le son par le réseau | Une plongée de six heures pèse environ 4 Go. Même 500 extraits par jour demandent six heures d'émission avec le modem prévu. On envoie des empreintes et un choix d'extraits. |
| Reconnaître les individus à bord | Le catalogue des animaux est sur le serveur, et un flotteur ne connaît que ce qu'il a entendu lui-même. À bord : détecter, découper, tracer l'empreinte. |
| Écouter en continu sur la carte principale | Environ trois semaines d'autonomie au lieu de près de trois mois. |
| Logiciel embarqué en C++ façon Arduino | Avec Rust, le même code tourne à bord, dans le simulateur et dans une page web. |
| Protocole MQTT | Il est fait pour des liaisons permanentes ; la nôtre dure quelques minutes par jour. Un seul échange HTTPS par remontée. |
| Bibliothèques NetCDF ou HDF5 pour lire les courants | Elles traînent du code C et un outil de compilation. Les fichiers utilisés sont simples : un petit lecteur écrit à la main suffit. |
| Une carte des courants seule pour guider un flotteur | En simulation, une carte vieille de trois jours fait moins bien que ne rien chercher. Il faut la corriger avec la dérive mesurée. |

## Le projet

| Idée | Pourquoi elle a été écartée |
|---|---|
| Compter sur le repêchage pour récupérer les données | C'est là qu'il y aura le plus de pertes. Les données doivent passer par le réseau ; le repêchage sert à récupérer la machine. |
| Financement par des royalties sur le chiffre d'affaires | Un projet ouvert et désintéressé n'a pas de chiffre d'affaires à reverser. |
| Les noms Ludion, Sears, SeaStarLink | Le premier ne dit rien à personne, les deux autres sont ou contiennent des marques connues. |
