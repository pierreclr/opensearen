"""Schémas et pictogrammes du site, en SVG écrits à la main. Importé par build.py."""
PVC, PVC2, INK, SOFT, SEA, WARM, GREEN = "#4a4e55", "#33363b", "#15202b", "#5d6b78", "#0f5e9c", "#e8792a", "#2a9d5c"
FONT = 'font-family="-apple-system, system-ui, sans-serif"'

def cyl(x, y, w, h, fill=PVC, end="#6b7078", hollow=True):
    """Cylindre couché : corps, bout visible à droite."""
    r = h * 0.22
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/><ellipse cx="{x}" cy="{y + h / 2}" rx="{r}" ry="{h / 2}" fill="{fill}"/><ellipse cx="{x + w}" cy="{y + h / 2}" rx="{r}" ry="{h / 2}" fill="{end}"/>'
    if hollow: s += f'<ellipse cx="{x + w}" cy="{y + h / 2}" rx="{r * 0.72}" ry="{h / 2 * 0.78}" fill="#1c1e21"/>'
    return s

PICTO = {
    "tube": cyl(14, 32, 92, 26),
    "cap": cyl(40, 22, 36, 46, hollow=False),
    "union": cyl(18, 30, 84, 30) + cyl(42, 18, 34, 54, PVC2, "#555960") + "".join(f'<rect x="{46 + 6 * i}" y="18" width="2.5" height="54" fill="#5d6168"/>' for i in range(5)),
    "sleeve": cyl(34, 22, 48, 46),
    "reducer": cyl(22, 18, 34, 54, hollow=False) + cyl(56, 30, 26, 30, hollow=False) + cyl(82, 37, 18, 16),
    "tank": cyl(40, 30, 44, 30) + cyl(30, 14, 10, 62, PVC2, "#555960", False) + "".join(f'<rect x="{48 + 6 * i}" y="30" width="1.5" height="30" fill="#6b7078"/>' for i in range(6)),
    "compression": cyl(22, 28, 44, 34, hollow=False) + cyl(64, 20, 30, 50, PVC2, "#555960"),
    "actuator": cyl(12, 38, 60, 16, "#5a6070", "#7a8090", False) + cyl(70, 42, 36, 8, "#c6c8ce", "#e3e5ea", False) + '<rect x="10" y="54" width="34" height="22" rx="3" fill="#464b58"/>',
    "cell": cyl(26, 28, 62, 34, "#d6a03a", "#e9c46a", False) + cyl(92, 40, 5, 10, "#c6c8ce", "#e3e5ea", False) + '<rect x="34" y="28" width="14" height="34" fill="#2b2d31"/>',
    "board": '<rect x="18" y="22" width="84" height="46" rx="4" fill="#24704c"/><rect x="28" y="30" width="24" height="18" fill="#c6c8ce"/><rect x="60" y="32" width="14" height="14" fill="#1c1e21"/><rect x="80" y="30" width="14" height="8" fill="#1c1e21"/><rect x="28" y="54" width="60" height="6" fill="#d6a03a"/>',
    "hydrophone": '<path d="M12 62 C 30 20, 50 70, 66 46" fill="none" stroke="#1c1e21" stroke-width="3"/>' + cyl(66, 34, 30, 24, "#1c1e21", "#3a3d42", False),
    "glue": '<rect x="42" y="30" width="36" height="44" rx="3" fill="#c0392b"/><rect x="42" y="44" width="36" height="16" fill="#f4f6f8"/><rect x="50" y="18" width="20" height="12" fill="#2b2d31"/>',
    "resin": '<rect x="24" y="34" width="30" height="40" rx="3" fill="#b08a5a"/><rect x="30" y="24" width="18" height="10" fill="#2b2d31"/><rect x="64" y="42" width="24" height="32" rx="3" fill="#d9c7a3"/><rect x="69" y="34" width="14" height="8" fill="#2b2d31"/>',
    "print": '<ellipse cx="60" cy="48" rx="40" ry="18" fill="#f0aa5a"/><ellipse cx="60" cy="44" rx="40" ry="18" fill="#f6c183"/><ellipse cx="72" cy="44" rx="11" ry="5" fill="#fff"/>',
    "sensor": '<rect x="38" y="28" width="44" height="36" rx="3" fill="#6a3d9a"/><circle cx="60" cy="46" r="9" fill="#c6c8ce"/><circle cx="60" cy="46" r="3" fill="#1c1e21"/>',
    "lead": '<path d="M30 70 L40 34 H80 L90 70 Z" fill="#7b7f88"/><rect x="40" y="26" width="40" height="8" fill="#5a5e66"/>',
}
def picto(name):
    return f'<svg viewBox="0 0 120 90" role="img" aria-hidden="true">{PICTO[name]}</svg>'

def box(x, y, w, h, title, lines, fill="#fff", stroke="#dde3e9", ink=INK):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/><text x="{x + w / 2}" y="{y + 28}" text-anchor="middle" font-weight="700" font-size="17" fill="{ink}">{title}</text>'
    for i, line in enumerate(lines): s += f'<text x="{x + w / 2}" y="{y + 52 + 20 * i}" text-anchor="middle" font-size="14" fill="{SOFT if ink == INK else "#cfe3f5"}">{line}</text>'
    return s
def arrow(x1, y1, x2, y2, color, label, sub="", above=True):
    my, mx = (y1 + y2) / 2, (x1 + x2) / 2
    s = f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="3" fill="none" marker-end="url(#a{color[1:]})"/>'
    s += f'<text x="{mx}" y="{my - 9 if above else my + 21}" text-anchor="middle" font-size="14" font-weight="600" fill="{INK}">{label}</text>'
    if sub: s += f'<text x="{mx}" y="{my + 19 if above else my + 39}" text-anchor="middle" font-size="13" fill="{SOFT}">{sub}</text>'
    return s
def frame(w, h, body):
    marks = "".join(f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="{c}"/></marker>' for c in (SEA, WARM, GREEN, SOFT))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" {FONT}><defs>{marks}</defs><rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>'

def power():
    """Qui alimente quoi. Tensions lues sur les fiches des fabricants."""
    b = box(20, 150, 230, 120, "18 piles D en série", ["27 V neuves", "18 V en fin de vie"], "#fdf6e3", "#d6a03a")
    b += box(300, 150, 150, 120, "Mesure", ["tension et courant :", "état des piles,", "effort du vérin"])
    b += box(500, 40, 210, 100, "Commande du vérin", ["pont en H, 6,5 à 45 V", "limite le courant à 2 A"]) + box(760, 40, 230, 100, "Vérin 12 V", ["commandé par impulsions", "quelques secondes à la fois"], "#fdf3ea", WARM)
    b += box(500, 280, 210, 100, "Régulateur 5 V", ["abaisseur, 5,3 à 36 V", "1 mA au repos"]) + box(760, 200, 230, 120, "Carte principale", ["ESP32-S3, modem, GPS", "5 V par sa prise USB-C", "fabrique son propre 3,3 V"], "#0b2f4f", "#0b2f4f", "#fff")
    b += box(760, 350, 230, 100, "Carte audio", ["5 V et 3,3 V", "préamplificateur + hydrophone"]) + box(760, 480, 230, 80, "Capteurs", ["3,3 V : pression, température,", "lumière, baromètre, fuite"])
    b += arrow(255, 210, 292, 210, WARM, "") + f'<path d="M450 190 Q475 190 475 90 L492 90" stroke="{WARM}" stroke-width="3" fill="none" marker-end="url(#a{WARM[1:]})"/><path d="M450 230 Q475 230 475 330 L492 330" stroke="{WARM}" stroke-width="3" fill="none" marker-end="url(#a{WARM[1:]})"/>'
    b += arrow(715, 90, 752, 90, WARM, "") + f'<path d="M710 320 Q735 320 735 260 L752 260" stroke="{SEA}" stroke-width="3" fill="none" marker-end="url(#a{SEA[1:]})"/><path d="M710 340 Q735 340 735 400 L752 400" stroke="{SEA}" stroke-width="3" fill="none" marker-end="url(#a{SEA[1:]})"/>'
    b += f'<path d="M875 320 L875 342" stroke="{GREEN}" stroke-width="3" fill="none" marker-end="url(#a{GREEN[1:]})"/><path d="M990 260 Q1004 260 1004 520 L998 520" stroke="{GREEN}" stroke-width="3" fill="none" marker-end="url(#a{GREEN[1:]})"/>'
    b += f'<text x="20" y="330" font-size="13" fill="{WARM}" font-weight="600">tension des piles (18 à 27 V)</text><text x="20" y="350" font-size="13" fill="{SEA}" font-weight="600">5 V</text><text x="60" y="350" font-size="13" fill="{GREEN}" font-weight="600">3,3 V</text>'
    b += f'<text x="20" y="400" font-size="13" fill="{INK}" font-weight="600">Pourquoi une seule série de 18 ?</text><text x="20" y="420" font-size="13" fill="{SOFT}">La commande du vérin s\'arrête sous 6,5 V. Six piles en série</text><text x="20" y="438" font-size="13" fill="{SOFT}">y tombent, sous charge, bien avant d\'être vides.</text><text x="20" y="456" font-size="13" fill="{SOFT}">Dix-huit en série restent au-dessus jusqu\'au bout,</text><text x="20" y="474" font-size="13" fill="{SOFT}">et il n\'y a plus de carte de commutation à concevoir.</text>'
    return frame(1010, 580, b)

def exchange():
    """Ce qui s'échange pendant une remontée : quelques minutes de réseau."""
    b = box(30, 60, 230, 330, "Le flotteur", ["en surface,", "quelques minutes"], "#0b2f4f", "#0b2f4f", "#fff") + box(740, 60, 230, 330, "Le serveur", ["reçoit, range,", "décide de la suite"])
    rows = [(115, SEA, "1 · Son état", "position GPS, piles, alertes · 40 octets", 1), (175, SEA, "2 · Ses détections", "heure, durée, empreinte du son · 120 octets chacune", 1),
            (235, SEA, "3 · Des extraits sonores choisis", "le son brut, pour l'archive · environ 500 ko chacun", 1), (295, GREEN, "4 · Accusé de réception", "le flotteur peut effacer ce qui est arrivé", -1),
            (355, WARM, "5 · Sa prochaine mission", "profondeur, durée, rythme d'écoute · 16 octets", -1)]
    for y, c, label, sub, way in rows: b += arrow(270 if way > 0 else 730, y, 730 if way > 0 else 270, y, c, label, sub)
    b += f'<text x="500" y="34" text-anchor="middle" font-size="15" fill="{SOFT}">Un seul échange par remontée. Sans réseau, le flotteur garde tout et suit son programme par défaut.</text>'
    return frame(1000, 420, b)

def loop():
    """La boucle de la flotte : mesurer, rassembler, corriger la carte, redonner une mission."""
    b = box(40, 40, 250, 110, "Les flotteurs", ["plongent, écoutent,", "dérivent avec l'eau"], "#0b2f4f", "#0b2f4f", "#fff") + box(710, 40, 250, 110, "Le serveur", ["rassemble ce que", "chaque flotteur envoie"])
    b += box(710, 330, 250, 110, "La carte des courants", ["corrigée par la dérive", "que les flotteurs ont mesurée"]) + box(40, 330, 250, 110, "Les missions", ["une profondeur par flotteur :", "rester, s'écarter, rentrer"])
    b += arrow(300, 95, 700, 95, SEA, "positions, sons, mesures") + arrow(835, 160, 835, 320, SEA, "", "") + arrow(700, 385, 300, 385, WARM, "où chaque courant emmène") + arrow(165, 320, 165, 160, WARM, "", "")
    b += box(375, 185, 250, 110, "Les gens", ["construisent, mettent à l'eau,", "repêchent, relancent"], "#fdf3ea", WARM) + box(375, 470, 250, 80, "L'archive ouverte", ["sons bruts et mesures, pour tous"], "#eaf6ef", GREEN)
    b += f'<path d="M380 240 L300 150" stroke="{SOFT}" stroke-width="2" stroke-dasharray="5 5" fill="none" marker-end="url(#a{SOFT[1:]})"/><path d="M710 150 L630 215" stroke="{SOFT}" stroke-width="2" stroke-dasharray="5 5" fill="none" marker-end="url(#a{SOFT[1:]})"/>'
    b += f'<text x="700" y="198" font-size="13" fill="{SOFT}">« un flotteur</text><text x="700" y="215" font-size="13" fill="{SOFT}">est à repêcher</text><text x="700" y="232" font-size="13" fill="{SOFT}">près de chez vous »</text>'
    b += f'<path d="M835 440 Q835 510 635 510" stroke="{GREEN}" stroke-width="3" fill="none" marker-end="url(#a{GREEN[1:]})"/>'
    return frame(1000, 570, b)

# Version anglaise des schémas : chaque texte français, entier, et sa traduction.
EN = {
    "18 piles D en série": "18 D cells in series", "27 V neuves": "27 V when new", "18 V en fin de vie": "18 V at end of life", "Mesure": "Metering", "tension et courant :": "voltage and current:", "état des piles,": "battery state,",
    "effort du vérin": "actuator effort", "Commande du vérin": "Actuator driver", "pont en H, 6,5 à 45 V": "H-bridge, 6.5 to 45 V", "limite le courant à 2 A": "limits current to 2 A", "Vérin 12 V": "12 V actuator",
    "commandé par impulsions": "driven by pulses", "quelques secondes à la fois": "a few seconds at a time", "Régulateur 5 V": "5 V regulator", "abaisseur, 5,3 à 36 V": "step-down, 5.3 to 36 V", "1 mA au repos": "1 mA when idle",
    "Carte principale": "Main board", "5 V par sa prise USB-C": "5 V through its USB-C port", "fabrique son propre 3,3 V": "makes its own 3.3 V", "Carte audio": "Audio board", "5 V et 3,3 V": "5 V and 3.3 V",
    "préamplificateur + hydrophone": "preamplifier + hydrophone", "Capteurs": "Sensors", "3,3 V : pression, température,": "3.3 V: pressure, temperature,", "lumière, baromètre, fuite": "light, barometer, leak",
    "tension des piles (18 à 27 V)": "battery voltage (18 to 27 V)", "3,3 V": "3.3 V", "Pourquoi une seule série de 18 ?": "Why a single string of 18?",
    "La commande du vérin s'arrête sous 6,5 V. Six piles en série": "The actuator driver stops below 6.5 V. Six cells in series", "y tombent, sous charge, bien avant d'être vides.": "fall to it under load, well before they are empty.",
    "Dix-huit en série restent au-dessus jusqu'au bout,": "Eighteen in series stay above it to the end,", "et il n'y a plus de carte de commutation à concevoir.": "and there is no switching board left to design.",
    "Le flotteur": "The float", "en surface,": "at the surface,", "quelques minutes": "a few minutes", "Le serveur": "The server", "reçoit, range,": "receives, files,", "décide de la suite": "decides what comes next",
    "1 · Son état": "1 · Its state", "position GPS, piles, alertes · 40 octets": "GPS position, batteries, alerts · 40 bytes", "2 · Ses détections": "2 · Its detections",
    "heure, durée, empreinte du son · 120 octets chacune": "time, duration, sound fingerprint · 120 bytes each", "3 · Des extraits sonores choisis": "3 · Selected sound clips",
    "le son brut, pour l'archive · environ 500 ko chacun": "raw sound, for the archive · about 500 kB each", "4 · Accusé de réception": "4 · Acknowledgement", "le flotteur peut effacer ce qui est arrivé": "the float can erase what has arrived",
    "5 · Sa prochaine mission": "5 · Its next mission", "profondeur, durée, rythme d'écoute · 16 octets": "depth, duration, listening rate · 16 bytes",
    "Un seul échange par remontée. Sans réseau, le flotteur garde tout et suit son programme par défaut.": "A single exchange per surfacing. Without network, the float keeps everything and follows its default program.",
    "Les flotteurs": "The floats", "plongent, écoutent,": "dive, listen,", "dérivent avec l'eau": "drift with the water", "rassemble ce que": "gathers what", "chaque flotteur envoie": "each float sends",
    "La carte des courants": "The current map", "corrigée par la dérive": "corrected by the drift", "que les flotteurs ont mesurée": "the floats measured", "Les missions": "The missions", "une profondeur par flotteur :": "one depth per float:",
    "rester, s'écarter, rentrer": "stay, move away, come home", "positions, sons, mesures": "positions, sounds, measurements", "où chaque courant emmène": "where each current leads", "Les gens": "The people",
    "construisent, mettent à l'eau,": "build, launch,", "repêchent, relancent": "pick up, relaunch", "L'archive ouverte": "The open archive", "sons bruts et mesures, pour tous": "raw sound and measurements, for all",
    "« un flotteur": "“a float", "est à repêcher": "needs picking up", "près de chez vous »": "near you”",
}
SAME = {"ESP32-S3, modem, GPS", "5 V"}                      # textes identiques dans les deux langues

def en(svg):
    """Le même schéma en anglais. Échoue si un texte n'a pas de traduction : on ne publie pas un schéma à moitié traduit."""
    import re
    def swap(m):
        text = m.group(1)
        assert text in EN or text in SAME, f"schéma : pas de traduction anglaise pour « {text} »"
        return ">" + EN.get(text, text) + "</text>"
    return re.sub(r">([^<>]+)</text>", swap, svg)
