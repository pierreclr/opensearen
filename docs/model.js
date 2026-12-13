"use strict";
// Maquette 3D détaillée du flotteur, version 4 : coque de 110 mm en raccords de plomberie collés, vérin électrique du commerce, tube plongeur coulissant dans un raccord à compression.
// Rendu fait à la main sur un canevas : des faces triées par profondeur. Cotes en millimètres, z depuis le bas du tube de coque.
const TAU = 2 * Math.PI, T = 850;                                   // longueur du tube de coque
const GROUPS = { coque: "Coque et fermeture", energie: "Énergie", flottabilite: "Flottabilité", electronique: "Électronique", capteurs: "Capteurs et son", cables: "Câblage", assemblages: "Collages et joints" };

// ---------------------------------------------------------------- formes
function cyl(cx, cy, r, z0, z1, n = 18) {
  const f = [], ring = []; for (let i = 0; i < n; i++) { const a = TAU * i / n; ring.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
  for (let i = 0; i < n; i++) { const a = ring[i], b = ring[(i + 1) % n], m = TAU * (i + 0.5) / n; f.push({ p: [[a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1]], n: [Math.cos(m), Math.sin(m), 0] }); }
  f.push({ p: ring.map(q => [q[0], q[1], z1]), n: [0, 0, 1] }, { p: ring.map(q => [q[0], q[1], z0]), n: [0, 0, -1] });
  return f;
}
function ring(cx, cy, ri, ro, z0, z1, n = 30) {                      // tube creux, avec son épaisseur
  const f = [], at = (r, i) => { const a = TAU * i / n; return [cx + r * Math.cos(a), cy + r * Math.sin(a)]; };
  for (let i = 0; i < n; i++) {
    const m = TAU * (i + 0.5) / n, nx = Math.cos(m), ny = Math.sin(m), a = at(ro, i), b = at(ro, i + 1), c = at(ri, i), d = at(ri, i + 1);
    f.push({ p: [[a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1]], n: [nx, ny, 0] }, { p: [[c[0], c[1], z0], [d[0], d[1], z0], [d[0], d[1], z1], [c[0], c[1], z1]], n: [-nx, -ny, 0] },
           { p: [[a[0], a[1], z1], [b[0], b[1], z1], [d[0], d[1], z1], [c[0], c[1], z1]], n: [0, 0, 1] }, { p: [[a[0], a[1], z0], [b[0], b[1], z0], [d[0], d[1], z0], [c[0], c[1], z0]], n: [0, 0, -1] });
  }
  return f;
}
function box(x0, x1, y0, y1, z0, z1) {
  const P = (x, y, z) => [x, y, z];
  return [{ p: [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], n: [0, -1, 0] }, { p: [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], n: [0, 1, 0] },
          { p: [P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)], n: [-1, 0, 0] }, { p: [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], n: [1, 0, 0] },
          { p: [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], n: [0, 0, 1] }, { p: [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)], n: [0, 0, -1] }];
}
const polar = (r, deg) => [r * Math.cos(deg * Math.PI / 180), r * Math.sin(deg * Math.PI / 180)];

// ---------------------------------------------------------------- pièces
// Chaque pièce : id, groupe, nom, couleur, faces ; shell = enveloppe (transparente ou coupée) ; fixed = reste dans le tube quand on sort le bloc intérieur.
function build(ml) {
  const parts = [], add = (id, group, name, color, faces, info, o = {}) => { parts.push(Object.assign({ id, group, name, color, faces, info, wires: [] }, o)); };
  const wire = (id, name, color, points, info, width = 1.6) => { parts.push({ id, group: "cables", name, color, faces: [], wires: [points], info, width }); };
  const PVC = [176, 182, 192], PVC2 = [150, 156, 168], STEEL = [198, 200, 206], CELL = [214, 160, 58], DARK = [52, 56, 66], PCB = [36, 112, 76], GLUE = [150, 90, 200], SEAL = [220, 60, 60], PRINT = [240, 170, 90];
  const CX = 14, out = ml / 0.804, pz = -40 - out, ptop = pz + 370;                              // axe du plongeur ; millimètres sortis ; bas et haut du tube plongeur
  const cells = [100, 180, 260].map(a => polar(29.8, a)), rods = [[CX, 36], [CX, -36]], RINGS = [243, 425, 607];

  // --- coque
  add("tube", "coque", "Tube de coque", PVC, ring(0, 0, 48.4, 55, 0, T, 36), { role: "C'est la coque : elle garde tout au sec et résiste à la pression de l'eau.", made: "Tube PVC rigide pression de 110 mm, paroi de 6,6 mm, classe 16 bars, coupé à 850 mm.",
    join: "Collé en bas dans un bouchon, en haut dans le raccord union.", link: "Seul, il tient 30 m avec une marge de 3. Tout l'intérieur est dessiné pour rentrer aussi dans un tube de classe 20 (paroi de 8,1 mm).", source: "37,56 € le mètre (connexion-pression.com). Épaisseur confirmée par un autre vendeur." }, { shell: true, fixed: true });
  add("fond", "coque", "Bouchon du bas", PVC2, [...ring(0, 0, 55, 62, -2, 61, 36), ...cyl(0, 0, 62, -14, -2, 36)], { role: "Ferme le bas du tube. Il est percé d'un seul trou, décalé de 14 mm, pour la traversée.", made: "Bouchon femelle à coller de 110 mm, en PVC pression.",
    join: "Collé sur le tube à la colle PVC pression.", link: "Le trou est décalé parce que la tige du vérin n'est pas au centre de son boîtier.", source: "13,22 €. À vérifier : son fond doit être plat pour que le joint de la traversée porte." }, { shell: true, fixed: true });
  RINGS.forEach((z, i) => add("anneau" + i, "coque", "Anneaux de renfort", PVC2, ring(0, 0, 55, 62, z - 64, z + 64, 36), { role: "Trois anneaux collés autour du tube l'empêchent de s'ovaliser : il ne peut s'écraser qu'entre deux anneaux, ce qui demande bien plus de pression.", made: "Manchons à coller de 110 mm, classe 16, dont on a limé la butée centrale. Bords chanfreinés.",
    join: "Enfilés et collés à la colle PVC, avant le bouchon et l'union.", link: "Travées de 18 cm : tenue calculée de 51 bars au lieu de 18, soit environ 80 m avec la marge de 3.", source: "13,33 € pièce. Calcul à confirmer par l'essai de la coque vide au bout d'une corde." }, { shell: true, fixed: true, same: "anneau0" }));
  add("embout", "coque", "Embout de l'union, collé sur le tube", PVC2, ring(0, 0, 55, 65, T - 61, T + 6, 36), { role: "Moitié basse du raccord union : elle reste sur le tube.", made: "Fait partie du raccord union trois pièces de 110 mm, classe 16.", join: "Collé sur le tube.", link: "", source: "55,46 € l'union complète." }, { shell: true, fixed: true });
  add("ecrou", "coque", "Écrou de l'union", [120, 128, 142], ring(0, 0, 65, 78, T - 26, T + 40, 36), { role: "C'est la seule fermeture démontable. On le dévisse à la main.", made: "Grosse bague filetée du raccord union.", join: "Vissé à la main ; il écrase le joint.", link: "", source: "Fourni avec le raccord." }, { shell: true });
  add("douille", "coque", "Douille de l'union et manchette", PVC2, [...ring(0, 0, 55, 65, T + 10, T + 71, 36), ...ring(0, 0, 48.4, 55, T + 10, T + 135, 36)], { role: "Moitié haute de l'union, prolongée par un bout de tube : c'est le chapeau qu'on retire.", made: "Douille du raccord union et 125 mm de tube de 110.", join: "Collées.", link: "Le bloc intérieur vient buter dessous : c'est le chapeau qui reprend la poussée du vérin.", source: "La manchette disparaît si la réduction s'emboîte directement dans l'union : à vérifier." }, { shell: true });
  add("reduchaut", "coque", "Réductions du haut, de 110 vers 25", PVC2, [...ring(0, 0, 55, 62, T + 74, T + 135, 36), ...ring(0, 0, 12.5, 62, T + 135, T + 147, 36), ...ring(0, 0, 12.5, 25, T + 147, T + 178, 30)], { role: "Ferment le haut et tiennent le mât.", made: "Deux réductions à coller : 110 vers 50, puis 50 vers 25.", join: "Collées l'une dans l'autre.", link: "", source: "15,48 € et 1,33 €." }, { shell: true });
  add("mat", "coque", "Mât", [236, 128, 48], ring(0, 0, 9.7, 12.5, T + 147, T + 412, 20), { role: "Seule partie qui sort de l'eau en surface. Les antennes sont dedans, à l'air.", made: "Tube PVC pression de 25 mm, classe 25, coupé à 265 mm.", join: "Collé dans la réduction. Sommet fermé par un bouchon collé.", link: "", source: "4,37 € le mètre." }, { shell: true });
  add("bouchonmat", "coque", "Bouchon du mât et feu", [250, 214, 80], cyl(0, 0, 15, T + 406, T + 424, 20), { role: "Ferme le mât. Une diode y clignote la nuit.", made: "Bouchon à coller de 25 mm.", join: "Collé.", link: "", source: "0,79 €." });

  // --- flottabilité
  add("traversee", "flottabilite", "Traversée de réservoir", PVC2, [...ring(CX, 0, 16.5, 22, -34, 22, 24), ...ring(CX, 0, 22, 31, 0, 9, 24), ...ring(CX, 0, 22, 31, -30, -16, 24)], { role: "Fait passer le plongeur à travers le fond. Elle se serre comme un boulon creux, de part et d'autre du bouchon.", made: "Traversée de réservoir de 32, filetage 1 pouce 1/4, en PVC pression.",
    join: "Passée dans le trou du bouchon, serrée par son écrou, avec son joint plat.", link: "Son filetage reçoit le raccord à compression.", source: "12,70 €. À vérifier : son passage intérieur (il faudra sans doute l'aléser à 32,5 mm) et sa tenue en pression." }, { shell: true, fixed: true });
  add("raccord", "flottabilite", "Raccord à compression", [100, 108, 124], [...ring(CX, 0, 16.3, 25, 22, 82, 24), ...ring(CX, 0, 16.3, 31, 82, 110, 24)], { role: "C'est l'étanchéité qui glisse : ses joints serrent l'extérieur du tube plongeur, la cote que le fabricant garantit.", made: "Raccord à compression de 32, classe 16, taraudé 1 pouce 1/4, dont on retire la bague d'agrippage.",
    join: "Vissé sur la traversée. L'écrou est côté sec, comme dans son usage normal.", link: "Deux joints l'un derrière l'autre, avec de la graisse silicone entre les deux et un détecteur de fuite.", source: "6,30 €. Premier essai à faire : tube coulissant cent fois sous 5 bars d'eau. Le montage du second joint reste à définir." }, { shell: true, fixed: true });
  add("plongeur", "flottabilite", "Tube plongeur", [214, 220, 232], ring(CX, 0, 13.6, 16, pz, ptop, 24), { role: "C'est lui le piston. Plein de résine, il sort sous la coque : le flotteur prend plus de place sans peser plus, donc il monte. Il rentre : le flotteur descend.", made: "Tube PVC pression de 32 mm, classe 16, coupé à 370 mm.",
    join: "Enfilé par le haut à travers le raccord, bout chanfreiné et graissé. Il ressort par le haut avec tout le bloc intérieur.", link: "20 cm de course pour 160 ml. À 30 m, l'eau le repousse avec 24 kg ; à 60 m, 49 kg. Le vérin en fournit 150.", source: "4,21 € le mètre." }, { shell: true });
  add("resine", "capteurs", "Tête de sonde : plongeur rempli de résine", [120, 100, 80], cyl(CX, 0, 13.4, pz, ptop - 45, 18), { role: "Remplit le plongeur : il n'y a plus de vide où l'eau pourrait entrer, donc une fuite à un capteur ne mène nulle part. Le tube garde son diamètre et passe dans le raccord. Tous les capteurs qui touchent l'eau sont enrobés dedans, leurs fils remontent au sec dans le tube.", made: "Résine époxy coulée en plusieurs fois sur toute la hauteur du tube, sauf les 45 mm du haut où entre la tige du vérin.", join: "Coulée dans le tube, capteurs en place.", link: "Changer de capteurs, c'est changer de plongeur : un bout de tube de 32 et une coulée de résine. La coque n'a aucun autre trou.", source: "À fabriquer. C'est la seule pièce coulée du flotteur." });
  add("tige", "flottabilite", "Tige du vérin", STEEL, cyl(CX, 0, 10, ptop - 30, 350, 12), { role: "La tige qui sort du vérin. Son bout entre dans le haut du plongeur.", made: "Tige d'origine du vérin, avec son œillet.", join: "Un axe traverse le plongeur et l'œillet.", link: "", source: "" });
  add("axe", "flottabilite", "Axe de liaison, avec jeu", SEAL, box(CX - 19, CX + 19, -3, 3, ptop - 21, ptop - 15), { role: "Relie la tige au plongeur. Il a un millimètre de jeu : le vérin pousse et tire, mais ne force jamais le tube de travers.", made: "Axe inox de 6 mm et deux goupilles.", join: "Passé dans deux trous du plongeur.", link: "C'est ce jeu, avec le vérin suspendu par son œillet du haut, qui évite d'avoir à aligner le vérin au dixième.", source: "Quincaillerie." });
  add("verin", "flottabilite", "Vérin électrique", [70, 76, 90], [...cyl(CX, 0, 17.5, 345, 670, 20), ...box(CX - 57.5, CX + 17.5, -20, 20, 640, 670), ...cyl(CX - 37.5, 0, 20, 540, 640, 20), ...box(CX - 8, CX + 8, -5, 5, 670, 690)], { role: "Remplace le moteur, la vis, l'écrou, les guides et les fins de course. Sa tige sort ou rentre de 20 cm ; courant coupé, elle ne bouge plus.", made: "Vérin électrique 12 V du commerce, 1 500 N, fins de course intégrées. Section de 75 x 40 mm ; environ 325 mm de long en course de 200 mm.",
    join: "Suspendu par son œillet du haut à la plaque d'accroche : il se place tout seul dans l'axe du plongeur.", link: "Le moteur est à côté de la tige, d'où l'axe décalé de 14 mm.", source: "44 à 52 $ relevés en course de 300 mm. Longueur en course de 200 mm, forme de la tête et consommation à vérifier pièce en main." });
  add("plaqueverin", "flottabilite", "Plaque d'accroche du vérin", PRINT, cyl(0, 0, 46, 690, 698, 28), { role: "Reprend la poussée du vérin et la renvoie par les deux tiges jusqu'au chapeau. Elle centre aussi le bloc dans le tube.", made: "Disque de 92 mm imprimé en 3D, avec la chape du vérin.", join: "Écrous sur les deux tiges du châssis.", link: "", source: "À imprimer. PETG ou ASA, 8 mm d'épaisseur." });

  // --- énergie
  add("lest", "energie", "Lest", [120, 124, 134], cyl(-24, 0, 22, 10, 70, 24), { role: "Amène le flotteur au poids de l'eau qu'il déplace, et met ce poids tout en bas.", made: "Acier ou grenaille en sachet, autour du raccord : environ 1,2 kg en eau douce, 1,5 kg en mer (hardware/budget.py).", join: "Posé au fond.", link: "Marge de stabilité calculée : 10 à 11 cm.", source: "hardware/budget.py ; plusieurs masses sont estimées, à peser." }, { fixed: true });
  for (let s = 0; s < 6; s++) cells.forEach(([x, y], k) => { const z = 120 + 64 * s;
    add(`pile${k}_${s}`, "energie", `Piles, colonne ${k + 1}`, CELL, [...cyl(x, y, 17.1, z, z + 58, 16), ...cyl(x, y, 5, z + 58, z + 61.5, 8)], { role: `Colonne de six piles. Les trois colonnes sont reliées bout à bout : les dix-huit piles forment une seule série.`,
      made: "Piles alcalines D du commerce, environ 140 g.", join: "Empilées bout à bout dans un berceau imprimé, entre un ressort et un contact.",
      link: "Dix-huit piles en série donnent 27 V neuves et 18 V en fin de vie : toujours au-dessus des 6,5 V que demande la commande du vérin. Les trois colonnes entourent le plongeur puis la tige du vérin : aucune place perdue.", source: "En trois groupes de six, un groupe passait sous 6,5 V bien avant d'être vide. Le vérin 12 V est commandé par impulsions. Capacité sous appels de courant à mesurer." }, { same: `pile${k}_0` }); });
  add("plaquebas", "energie", "Cale du bas", PRINT, ring(CX, 0, 16.6, 30, 112, 119, 28), { role: "Repose sur l'écrou du raccord. Elle porte les ressorts des piles et guide le plongeur une deuxième fois.", made: "Pièce imprimée en 3D, percée à 33 mm pour le plongeur.", join: "Écrous sur les tiges.", link: "", source: "À imprimer." });
  add("berceau", "energie", "Berceaux des piles", PRINT, [308, 508].flatMap(z => cells.flatMap(([x, y]) => ring(x, y, 17.3, 18.4, z, z + 5, 16))), { role: "Tiennent les trois colonnes de piles à leur place, sans jeu, et centrent le bloc dans le tube.", made: "Deux étoiles imprimées en 3D.", join: "Enfilées sur les tiges.", link: "", source: "À imprimer." });
  cells.forEach(([x, y], k) => add("contact" + k, "energie", "Contacts du haut des piles", STEEL, cyl(x, y, 9, 504, 508, 12), { role: "Prend le courant en haut de chaque colonne.", made: "Plot en laiton sur le berceau du haut.", join: "", link: "", source: "À fabriquer." }, { same: "contact0" }));
  rods.forEach(([x, y], i) => add("tige" + i, "energie", "Tiges du châssis", STEEL, cyl(x, y, 2.5, 112, T + 100, 8), { role: "Deux tiges tiennent tout l'intérieur en un bloc, du raccord jusqu'au chapeau. Quand le vérin pousse le plongeur vers le bas, le bloc appuie vers le haut sur le chapeau.", made: "Tiges filetées inox M5 de 840 mm.",
    join: "Chaque cale est tenue par deux écrous.", link: "", source: "Quincaillerie." }, { same: "tige0" }));
  add("butee", "energie", "Butée et poignée", STEEL, box(CX - 4, CX + 4, -36, 36, T + 100, T + 108), { role: "Vient buter sous la réduction du haut, et sert de poignée pour sortir le bloc.", made: "Barrette.", join: "Écrous sur les tiges.", link: "", source: "À fabriquer." });

  // --- électronique
  const E = 705;
  add("support", "electronique", "Support des cartes", PRINT, box(-30, 30, -1.5, 1.5, E, E + 176), { role: "Plaque sur laquelle les cartes sont vissées, des deux côtés.", made: "Plaque de 60 x 176 x 3 mm, imprimée avec la plaque d'accroche.", join: "", link: "", source: "À imprimer." });
  add("carte", "electronique", "Carte principale", PCB, [...box(-18, 18, 5, 7, E + 18, E + 128), ...box(-10, 10, 7, 10.5, E + 93, E + 118), ...box(-9, 9, 7, 9.6, E + 53, E + 73), ...box(-8, 6, 7, 9, E + 24, E + 38)],
    { role: "Le cerveau. Elle dort presque tout le temps, se réveille pour mesurer la profondeur, commande le vérin, prend le point GPS et envoie les données par le réseau mobile.", made: "Carte toute faite : ESP32-S3, modem LTE-M SIM7080G avec GPS.", join: "Entretoises sur le support.", link: "", source: "LilyGO T-SIM7080G-S3, 41,64 € (OpenELAB)." });
  add("commutation", "electronique", "Carte de mesure des piles", PCB, [...box(-22, 22, -7, -5, E + 8, E + 44), ...box(-12, -4, -9.5, -7, E + 14, E + 38), ...box(4, 12, -9.5, -7, E + 14, E + 38)], { role: "Mesure la tension des piles et le courant tiré : elle dit ce qu'il reste d'énergie, et l'effort du vérin.", made: "Petit module de mesure de tension et de courant, du commerce.", join: "Vissée sur le support.", link: "", source: "À choisir, du commerce." });
  add("regulateur", "electronique", "Régulateur de tension", PCB, [...box(-22, -4, -7, -5, E + 52, E + 72), ...box(-18, -8, -11, -7, E + 56, E + 68)], { role: "Abaisse la tension des piles vers les 3,8 V de la carte.", made: "Petit module abaisseur à découpage.", join: "Vissé sur le support.", link: "", source: "Pololu D24V22F5 à 18,95 $ ; version à choisir." });
  add("commandemoteur", "electronique", "Commande du vérin", PCB, [...box(2, 24, -7, -5, E + 52, E + 76), ...box(8, 18, -9.5, -7, E + 58, E + 70)], { role: "Envoie le courant au vérin, dans un sens ou dans l'autre, et mesure ce courant : il donne l'effort, donc une seconde lecture de la profondeur.", made: "Module pont en H de 3,6 A, pour 6,5 à 45 V.", join: "Vissé sur le support.", link: "", source: "Adafruit DRV8871, 7,50 $." });
  add("audio", "electronique", "Carte audio", PCB, [...box(-22, 10, -7, -5, E + 84, E + 110), ...box(-12, 0, -9.5, -7, E + 90, E + 104)], { role: "Numérise le signal de l'hydrophone, et envoie l'impulsion du sondeur à la pastille émettrice.", made: "Convertisseur audio 24 bits et un petit étage de puissance.", join: "Vissée sur le support.", link: "", source: "Module PCM1808, 3 à 16 $ ; le reste est à concevoir." });
  add("barometre", "capteurs", "Baromètre intérieur", [40, 170, 90], box(10, 18, 7, 9.5, E + 132, E + 140), { role: "Mesure la pression de l'air dans le flotteur. Si elle monte, de l'eau entre : il remonte et prévient.", made: "Petit capteur de pression d'air sur carte.", join: "Vissé sur le support.", link: "", source: "À trouver." });
  add("antennes", "electronique", "Antennes", [90, 96, 110], [...box(-7, 7, -1, 1, T + 200, T + 320), ...box(-7, 7, -4, 2, T + 336, T + 352)], { role: "Réseau mobile et GPS. Elles ne marchent que hors de l'eau, d'où le mât.", made: "Antenne souple LTE et antenne GPS céramique.", join: "Collées dans le mât.", link: "", source: "Molex 146234 (4 à 7 €)." });

  // --- capteurs et son
  add("hydrophone", "capteurs", "Hydrophone", [34, 36, 42], [...cyl(CX, 0, 12.5, pz - 54, pz - 8, 16), ...cyl(CX, 0, 5, pz - 8, pz, 10)], { role: "L'oreille du flotteur : cétacés, bateaux, écho du sondeur. C'est l'instrument principal.", made: "Hydrophone du commerce, déjà étanche et étalonné, d'environ 25 mm de diamètre.", join: "Suspendu sous la tête de sonde ; son câble traverse la résine et remonte dans le plongeur.", link: "Il dépasse sous la coque même plongeur rentré. Plus étroit que le plongeur, il ressort par le haut avec lui.", source: "Modèle à choisir, autour de 80 €. Diamètre, profondeur admise et sensibilité à vérifier." });
  add("piezo", "capteurs", "Émetteur du sondeur", [214, 178, 96], cyl(CX - 4, 0, 9, pz + 3, pz + 6, 16), { role: "Envoie un son bref et fort vers le bas. L'hydrophone entend l'écho : on en tire la distance au fond.", made: "Pastille piézo de 18 à 20 mm, attaquée en haute tension par un petit transformateur.", join: "Enrobée dans la tête de sonde, à 3 mm de l'eau.", link: "", source: "Puissance et portée à mesurer en bassine puis en lac. Repli : un transducteur de sondeur de pêche." });
  add("temperature", "capteurs", "Sonde de température", [40, 170, 90], cyl(CX + 9, 5, 2.5, pz, pz + 14, 8), { role: "Température de l'eau à chaque profondeur : c'est la mesure la plus simple et l'une des plus utiles.", made: "Sonde numérique en doigt d'inox.", join: "Affleure sous la tête de sonde.", link: "", source: "À choisir ; viser 0,1 °C." });
  add("lumiere", "capteurs", "Capteur de lumière", [250, 214, 80], box(CX + 5, CX + 11, -9, -3, pz + 2, pz + 6), { role: "Mesure la lumière qui reste à chaque profondeur, donc la clarté de l'eau.", made: "Photodiode derrière une fenêtre de résine transparente.", join: "Enrobée dans la tête de sonde.", link: "", source: "À choisir. Elle regarde vers le bas : à essayer aussi dans le mât, vers le haut." });
  add("pression", "capteurs", "Capteur de pression", [40, 170, 90], box(CX - 5, CX + 5, 4, 12, pz + 16, pz + 24), { role: "Donne la profondeur. Il voit l'eau par un trou de 3 mm dans la tête de sonde.", made: "Petit module de pression 30 bars.", join: "Enrobé dans la résine.", link: "Le courant du vérin sert de vérification.", source: "Module MS5837, environ 19 $ ; enrobage à essayer sous pression." });
  add("fuite", "capteurs", "Détecteurs de fuite", SEAL, [...box(-40, -34, -4, 4, 2, 5), ...box(CX + 26, CX + 29, -3, 3, 50, 58)], { role: "Deux fils nus : la première goutte ferme le contact. Un au point le plus bas, un entre les deux joints du raccord, qui prévient avant que l'eau n'entre.", made: "Fils dénudés.", join: "", link: "", source: "À fabriquer." }, { fixed: true });

  // --- assemblages
  const glue = (id, name, faces, role, o) => add(id, "assemblages", name, GLUE, faces, { role, made: "Colle PVC pression (colle à solvant) : elle soude les deux pièces.", join: "Dégraisser, chanfreiner, encoller les deux faces, emboîter, ne plus toucher pendant 24 heures.", link: "", source: "" }, Object.assign({ overlay: true, shell: true }, o));
  glue("colle1", "Collage du bouchon du bas", ring(0, 0, 55, 55.8, 0, 61, 36), "Collage définitif du bouchon sur le tube.", { fixed: true });
  glue("colle2", "Collage des anneaux", RINGS.flatMap(z => ring(0, 0, 55, 55.8, z - 64, z + 64, 36)), "Soude chaque anneau au tube. Il travaille écrasé, jamais à l'arrachement.", { fixed: true });
  glue("colle4", "Collage de l'embout de l'union", ring(0, 0, 55, 55.8, T - 61, T, 36), "Collage définitif de l'embout sur le tube.", { fixed: true });
  glue("colle5", "Collages du chapeau", [...ring(0, 0, 55, 55.8, T + 74, T + 135, 36), ...ring(0, 0, 55, 55.8, T + 10, T + 71, 36)], "Collages de la douille et de la réduction sur la manchette.", {});
  glue("colle6", "Collage du mât", ring(0, 0, 12.5, 13.3, T + 147, T + 178, 20), "Scelle le mât dans la réduction du haut.", {});
  add("joint", "assemblages", "Joint torique de l'union", SEAL, ring(0, 0, 56, 60, T + 6, T + 10, 36), { role: "La seule étanchéité démontable de la coque, faite en usine.", made: "Joint torique fourni avec le raccord.", join: "Propre et légèrement graissé à chaque fermeture.", link: "", source: "Tenue à la pression extérieure à vérifier à la corde." }, { fixed: true });
  add("jointplongeur", "assemblages", "Joints du plongeur", SEAL, [...ring(CX, 0, 16, 19, 30, 36, 18), ...ring(CX, 0, 16, 19, 92, 98, 18)], { role: "Les deux joints qui frottent sur l'extérieur du tube plongeur. Ils retiennent l'eau sous pression.", made: "Joints du raccord à compression, graissés au silicone.", join: "", link: "", source: "C'est le point à surveiller en mer : ce qui se fixe sur le tube sorti peut les abîmer en rentrant." }, { overlay: true, fixed: true });
  add("jointtraversee", "assemblages", "Joint plat de la traversée", SEAL, ring(CX, 0, 22, 31, -2, 0, 24), { role: "Écrasé entre la traversée et le fond du bouchon.", made: "Joint fourni avec la traversée.", join: "", link: "", source: "" }, { overlay: true, fixed: true });

  // --- câblage
  const up = [[-8, 42], [-34, 30], [-8, -42]];
  cells.forEach(([x, y], k) => wire("alim" + k, k < 2 ? `Liaison entre les colonnes ${k + 1} et ${k + 2}` : "Fil positif des piles", [214, 40, 40], k < 2 ? [[x, y, 508], [up[k][0], up[k][1], 520], [up[k][0], up[k][1], 116], [cells[k + 1][0], cells[k + 1][1], 119]] : [[x, y, 508], [up[k][0], up[k][1], 530], [up[k][0], up[k][1], 690], [0, -9, E + 2], [0, -9, E + 14]], { role: k < 2 ? "Relie deux colonnes de piles pour n'en faire qu'une série." : "Amène les 18 à 27 V des piles à la carte de mesure.", made: "Fil souple rouge.", join: "Cosse sur le plot ; bornier côté carte.", link: "", source: "" }));
  wire("masse", "Fil commun (négatif)", [30, 30, 30], [[-30, 0, 119], [-40, -22, 130], [-40, -22, 690], [20, -9, E + 2], [20, -9, E + 10]], { role: "Retour du courant : le négatif de la série de piles.", made: "Fil souple noir.", join: "Cosse sur la cale du bas.", link: "", source: "" });
  wire("versregul", "Alimentation de la carte", [214, 40, 40], [[-14, -9, E + 44], [-14, -9, E + 52], [-22, -9, E + 62], [-26, 0, E + 78], [-16, 8, E + 88], [-16, 8, E + 100]], { role: "Du régulateur vers la carte principale.", made: "Deux fils fins.", join: "", link: "", source: "" });
  wire("versverin", "Fils du vérin", [240, 140, 30], [[14, -9, E + 52], [10, -24, 698], [-10, -26, 680], [CX - 37.5, -20, 620]], { role: "Courant du vérin, depuis la carte de commande.", made: "Deux fils d'origine du vérin.", join: "Bornier côté carte.", link: "", source: "" }, 2);
  wire("filpression", "Fils du capteur de pression", [40, 170, 90], [[CX + 4, 0, pz + 20], [CX + 11, 0, ptop - 40], [CX + 11, 6, ptop + 6], [22, 24, 400], [6, 42, 690], [8, 9, E + 20]], { role: "Liaison numérique du capteur de pression. Elle fait une boucle souple, puisque le plongeur bouge de 20 cm.", made: "Quatre fils fins très souples.", join: "", link: "", source: "" }, 1.4);
  wire("filhydro", "Câble de l'hydrophone", [60, 120, 230], [[CX, 0, pz], [CX - 11, 0, pz + 60], [CX - 11, 0, ptop - 40], [CX - 11, -6, ptop + 6], [22, -24, 400], [-2, -43, 690], [-10, -9, E + 84]], { role: "Amène le signal de l'hydrophone à la carte audio. Il fait une boucle souple, puisque le plongeur bouge de 20 cm.", made: "Câble blindé d'origine de l'hydrophone.", join: "", link: "", source: "" });
  wire("filsonde", "Fils de la tête de sonde", [230, 200, 40], [[CX + 8, 0, pz + 20], [CX + 11, -4, ptop - 40], [CX + 11, -2, ptop + 6], [24, 20, 400], [10, 42, 690], [14, 9, E + 30]], { role: "Émetteur du sondeur, température et lumière : un seul faisceau souple.", made: "Six fils fins très souples.", join: "", link: "", source: "" }, 1.4);
  wire("filfuite", "Fils des détecteurs de fuite", [230, 200, 40], [[-37, 0, 5, 1], [-44, 8, 20, 1], [-44, 10, 690, 1], [-12, 8, E + 20, 1]], { role: "Relient les détecteurs du fond à la carte.", made: "Fils fins, avec une prise à débrancher pour sortir le bloc.", join: "", link: "", source: "" }, 1.2);
  wire("coax", "Câbles des antennes", [130, 134, 144], [[-4, 9, E + 128], [-4, 6, E + 200], [-2, 0, T + 100], [-2, 0, T + 200]], { role: "Relient la carte aux antennes du mât.", made: "Deux câbles coaxiaux très fins.", join: "Connecteurs à pression sur la carte.", link: "", source: "" }, 1.4);
  wire("filfeu", "Fil du feu", [230, 200, 40], [[6, 9, E + 124], [6, 5, E + 200], [6, -3, T + 100], [6, -3, T + 406]], { role: "Alimente la diode du sommet du mât.", made: "Deux fils fins.", join: "", link: "", source: "" }, 1);
  return parts;
}

// ---------------------------------------------------------------- vue
const canvas = document.getElementById("view"), $ = id => document.getElementById(id);
const view = { yaw: 3.3, pitch: 0.12, zoom: 1, focus: 520 };
let parts = [], shown = [], selected = null, hovered = null, drag = null, off = Object.fromEntries(Object.keys(GROUPS).map(k => [k, false]));
const keyOf = p => p.same || p.id;

function rebuild() { parts = build(Number($("bladder").value)); draw(); }
function draw() {
  const k = devicePixelRatio || 1, w = canvas.clientWidth, h = canvas.clientHeight;
  if (canvas.width !== Math.round(w * k) || canvas.height !== Math.round(h * k)) { canvas.width = Math.round(w * k); canvas.height = Math.round(h * k); }
  const g = canvas.getContext("2d"); g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h);
  const cy = Math.cos(view.yaw), sy = Math.sin(view.yaw), cp = Math.cos(view.pitch), sp = Math.sin(view.pitch), scale = h / 1750 * view.zoom, pull = Number($("pull").value), mode = $("shell").value;
  const turn = (p, dz) => { const z = p[2] + dz - view.focus, x = p[0] * cy - p[1] * sy, y = p[0] * sy + p[1] * cy; return [x, y * cp - z * sp, y * sp + z * cp]; };
  const dir = n => { const x = n[0] * cy - n[1] * sy, y = n[0] * sy + n[1] * cy; return [x, y * cp - n[2] * sp, y * sp + n[2] * cp]; };
  const screen = q => [w / 2 + q[0] * scale, h / 2 - q[2] * scale], light = [0.45, -0.75, 0.5];
  shown = [];
  for (const part of parts) {
    if (off[part.group]) continue;
    const dz = part.fixed ? 0 : pull, key = keyOf(part), lit = key === selected, hot = key === hovered;
    let alpha = part.alpha || 1;
    if (part.shell && mode === "clear") alpha = part.group === "coque" ? 0.14 : 0.3;
    for (const f of part.faces) {
      const pts = f.p.map(p => turn(p, dz)), depth = f.p.reduce((s, p) => s + p[0] * sy + p[1] * cy, 0) / f.p.length;   // profondeur à plat : sinon l'inclinaison fait passer les longues faces de la coque devant l'intérieur
      if (part.shell && mode === "cut" && f.p.reduce((s, p) => s + p[0] * sy + p[1] * cy, 0) / f.p.length < -0.5) continue;      // moitié avant retirée
      const n = dir(f.n), shade = 0.52 + 0.48 * Math.max(0, n[0] * light[0] + n[1] * light[1] + n[2] * light[2]);
      shown.push({ part, key, depth: depth - (part.overlay ? 0.6 : 0), poly: pts.map(screen), shade, alpha, lit, hot });
    }
    for (const line of part.wires) for (let i = 1; i < line.length; i++) {
      const a = turn(line[i - 1], line[i - 1][3] ? 0 : dz), b = turn(line[i], line[i][3] ? 0 : dz);
      const flat = q => q[0] * sy + q[1] * cy; shown.push({ part, key, depth: (flat(line[i - 1]) + flat(line[i])) / 2 - 2, seg: [screen(a), screen(b)], lit, hot });
    }
  }
  shown.sort((a, b) => b.depth - a.depth);
  for (const s of shown) {
    const c = s.part.color.map(v => Math.round(v * (s.shade || 1))), tint = s.lit ? [40, 120, 255] : s.hot ? [255, 255, 255] : null;
    const mix = tint ? c.map((v, i) => Math.round(v * 0.55 + tint[i] * 0.45)) : c;
    if (s.seg) { g.strokeStyle = `rgb(${mix})`; g.lineWidth = Math.max(1, (s.part.width || 1.6) * scale * 1.6) + (s.lit ? 2 : 0); g.lineCap = "round"; g.beginPath(); g.moveTo(...s.seg[0]); g.lineTo(...s.seg[1]); g.stroke(); continue; }
    g.fillStyle = `rgba(${mix},${s.lit ? Math.max(s.alpha, 0.75) : s.alpha})`; g.beginPath(); s.poly.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fill();
    if (s.alpha === 1) { g.strokeStyle = `rgba(${mix.map(v => Math.round(v * 0.82))},1)`; g.lineWidth = 0.5; g.stroke(); }
  }
}
// Quelle pièce est sous le pointeur : on parcourt de l'avant vers l'arrière ; une paroi transparente ne compte qu'en dernier recours.
function pick(x, y) {
  let ghost = null;
  for (let i = shown.length - 1; i >= 0; i--) {
    const s = shown[i]; let hit = false;
    if (s.seg) { const [a, b] = s.seg, dx = b[0] - a[0], dy = b[1] - a[1], l2 = dx * dx + dy * dy || 1, t = Math.min(1, Math.max(0, ((x - a[0]) * dx + (y - a[1]) * dy) / l2)); hit = Math.hypot(x - a[0] - t * dx, y - a[1] - t * dy) < 4.5; }
    else { const p = s.poly; for (let j = 0, k = p.length - 1; j < p.length; k = j++) if ((p[j][1] > y) !== (p[k][1] > y) && x < (p[k][0] - p[j][0]) * (y - p[j][1]) / (p[k][1] - p[j][1]) + p[j][0]) hit = !hit; }
    if (!hit) continue;
    if (!s.seg && s.alpha < 0.5) { ghost = ghost || s.part; continue; }
    return s.part;
  }
  return ghost;
}
function select(part, center) {
  selected = part ? keyOf(part) : null;
  const info = part && part.info, row = (label, text) => text ? `<dt>${t(label)}</dt><dd>${t(text)}</dd>` : "";
  $("info").innerHTML = part ? `<h2>${t(part.name)}</h2><p class="group">${t(GROUPS[part.group])}</p><dl>${row("Ce que ça fait", info.role)}${row("De quoi c'est fait", info.made)}${row("Comment c'est assemblé", info.join)}${row("Branchements et chiffres", info.link)}${row("Où ça en est", info.source)}</dl>`
    : `<h2>${t("Clique sur une pièce")}</h2><p class='group'>${t("ou choisis-la dans la liste. Chaque pièce dit ce qu'elle fait, de quoi elle est faite et comment elle est assemblée.")}</p>`;
  if (part && center) { const zs = [...part.faces.flatMap(f => f.p.map(p => p[2])), ...part.wires.flat().map(p => p[2])]; view.focus = (Math.min(...zs) + Math.max(...zs)) / 2 + (part.fixed ? 0 : Number($("pull").value)); }
  for (const b of document.querySelectorAll("#list button")) b.classList.toggle("on", b.dataset.key === selected);
  draw();
}
function fillList() {
  const seen = new Set(); let html = "";
  for (const [group, title] of Object.entries(GROUPS)) {
    html += `<h3><label><input type="checkbox" data-group="${group}" checked> ${t(title)}</label></h3>`;
    for (const p of parts) if (p.group === group && !seen.has(keyOf(p))) { seen.add(keyOf(p)); html += `<button data-key="${keyOf(p)}">${t(p.name)}</button>`; }
  }
  $("list").innerHTML = html;
  for (const b of document.querySelectorAll("#list button")) b.addEventListener("click", () => select(parts.find(p => keyOf(p) === b.dataset.key), true));
  for (const c of document.querySelectorAll("#list input")) c.addEventListener("input", () => { off[c.dataset.group] = !c.checked; draw(); });
}
const at = e => { const r = canvas.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
canvas.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: e.clientY, yaw: view.yaw, pitch: view.pitch, focus: view.focus, moved: false, pan: e.shiftKey || e.button !== 0 }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener("pointermove", e => {
  if (!drag) { const p = pick(...at(e)), key = p ? keyOf(p) : null; if (key !== hovered) { hovered = key; canvas.style.cursor = p ? "pointer" : "grab"; canvas.title = p ? t(p.name) : ""; draw(); } return; }
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 4) drag.moved = true;
  if (drag.pan) view.focus = drag.focus + dy / (canvas.clientHeight / 1750 * view.zoom);
  else { view.yaw = drag.yaw + dx * 0.01; view.pitch = Math.min(1.4, Math.max(-1.0, drag.pitch + dy * 0.006)); }
  draw();
});
canvas.addEventListener("pointerup", e => { if (drag && !drag.moved) select(pick(...at(e)), false); drag = null; });
canvas.addEventListener("contextmenu", e => e.preventDefault());
canvas.addEventListener("wheel", e => { e.preventDefault(); if (e.ctrlKey || Math.abs(e.deltaY) > Math.abs(e.deltaX) && !e.shiftKey && e.deltaMode === 0 && Math.abs(e.deltaY) < 40 && !Number.isInteger(e.deltaY)) view.zoom = Math.min(12, Math.max(0.6, view.zoom * Math.exp(-e.deltaY * 0.01)));
  else if (e.shiftKey) view.focus += e.deltaY / (canvas.clientHeight / 1750 * view.zoom); else view.zoom = Math.min(12, Math.max(0.6, view.zoom * Math.exp(-e.deltaY * 0.002))); draw(); }, { passive: false });
for (const [id, zoom, focus] of [["all", 1, 520], ["headview", 3, 950], ["midview", 2.6, 560], ["lowview", 2.6, 0], ["cellview", 2.6, 310]]) $(id).addEventListener("click", () => { view.zoom = zoom; view.focus = focus + (id === "all" ? 0 : Number($("pull").value)); draw(); });
$("bladder").addEventListener("input", () => { $("bladderV").textContent = $("bladder").value + " ml"; rebuild(); });
$("pull").addEventListener("input", draw); $("shell").addEventListener("input", draw); addEventListener("resize", draw);
parts = build(60); fillList(); select(null); $("bladderV").textContent = "60 ml";
