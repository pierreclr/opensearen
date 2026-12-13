"""Schéma électronique du flotteur, au niveau des modules : qui est relié à quoi, sous quelle tension.

Écrit un schéma KiCad (hardware/electronics/opensearen.kicad_sch) à partir de la liste ci-dessous :
chaque module est une boîte avec ses broches, chaque broche porte le nom du fil auquel elle est reliée.
Deux broches qui portent le même nom sont reliées. Le schéma s'ouvre et se modifie ensuite dans KiCad.
Contrôle et image : kicad-cli sch erc / kicad-cli sch export svg (voir hardware/README.md).
Usage : python3 hardware/schematic.py
"""
import os, uuid

# Types de broches KiCad : w = alimentation fournie, p = alimentation reçue, i = entrée, o = sortie, b = bidirectionnelle, x = passive
KIND = {"w": "power_out", "p": "power_in", "i": "input", "o": "output", "b": "bidirectional", "x": "passive"}

# (repère, nom, note, colonne, ligne, broches de gauche, broches de droite) ; broche = (nom, fil, type)
MODULES = [
    ("BT1", "18 piles D en série", "27 V neuves, 18 V en fin de vie (1 V par pile)", 0, 1, [], [("+", "VBAT", "w"), ("-", "GND", "x")]),
    ("U2", "DRV8871", "pont en H, 6,5 à 45 V ; limite 2 A ; vérin 12 V commandé par impulsions", 2, 0, [("VM", "VBAT", "p"), ("IN1", "MOT_IN1", "i"), ("IN2", "MOT_IN2", "i"), ("GND", "GND", "x")], [("OUT1", "MOT_A", "o"), ("OUT2", "MOT_B", "o")]),
    ("M1", "Vérin électrique 12 V", "1 500 N, fins de course intégrées", 3, 0, [("A", "MOT_A", "x"), ("B", "MOT_B", "x")], []),
    ("U3", "Mesure tension et courant", "à choisir : effort du vérin, état des piles (le DRV8871 ne mesure rien)", 2, 1, [("IN+", "VBAT", "x"), ("VDD", "+3V3", "p"), ("GND", "GND", "x")], [("SDA", "SDA", "b"), ("SCL", "SCL", "i")]),
    ("U4", "Pololu D24V22F5", "abaisseur 5 V, entrée 5,3 à 36 V, 1 mA à vide", 2, 2, [("VIN", "VBAT", "p"), ("GND", "GND", "x")], [("VOUT", "+5V", "w")]),
    ("U5", "LilyGO T-SIM7080G-S3", "ESP32-S3, modem, GPS ; 5 V par la prise USB-C ou une pastille à souder", 3, 1,
     [("5V", "+5V", "p"), ("GND", "GND", "x"), ("SDA", "SDA", "b"), ("SCL", "SCL", "o"), ("MOT_IN1", "MOT_IN1", "o"), ("MOT_IN2", "MOT_IN2", "o"), ("FUITE1", "LEAK1", "i"), ("FUITE2", "LEAK2", "i")],
     [("3V3", "+3V3", "w"), ("I2S_SCK", "I2S_SCK", "o"), ("I2S_BCK", "I2S_BCK", "o"), ("I2S_LRCK", "I2S_LRCK", "o"), ("I2S_DIN", "I2S_DATA", "i"), ("TEMP", "TEMP", "b"), ("LUM", "LIGHT", "i"), ("SONDEUR", "PING", "o"), ("FEU", "LED", "o"), ("ANT_LTE", "ANT_LTE", "x"), ("ANT_GPS", "ANT_GPS", "x")]),
    ("U6", "PCM1808", "convertisseur audio 24 bits, 96 kHz ; 5 V et 3,3 V", 4, 0, [("VCC", "+5V", "p"), ("VDD", "+3V3", "p"), ("GND", "GND", "x"), ("SCKI", "I2S_SCK", "i"), ("BCK", "I2S_BCK", "i"), ("LRCK", "I2S_LRCK", "i"), ("DOUT", "I2S_DATA", "o")], [("VINL", "AUDIO", "i")]),
    ("U7", "Préamplificateur", "à concevoir : haute impédance", 5, 0, [("OUT", "AUDIO", "o"), ("VDD", "+3V3", "p"), ("GND", "GND", "x")], [("IN", "HYDRO", "i")]),
    ("MK1", "Hydrophone", "pastille piézo, sous le plongeur", 6, 0, [("SIG", "HYDRO", "x"), ("GND", "GND", "x")], []),
    ("U8", "MS5837-30BA", "pression, 30 bars, 2 mm ; 1,5 à 3,6 V", 4, 1, [("VDD", "+3V3", "p"), ("GND", "GND", "x"), ("SDA", "SDA", "b"), ("SCL", "SCL", "i")], []),
    ("U9", "Baromètre intérieur", "à choisir : alerte de fuite", 5, 1, [("VDD", "+3V3", "p"), ("GND", "GND", "x"), ("SDA", "SDA", "b"), ("SCL", "SCL", "i")], []),
    ("U10", "Sonde de température", "à choisir, 0,1 °C", 4, 2, [("VDD", "+3V3", "p"), ("GND", "GND", "x"), ("DQ", "TEMP", "b")], []),
    ("U11", "Capteur de lumière", "à choisir : photodiode", 5, 2, [("VDD", "+3V3", "p"), ("GND", "GND", "x"), ("OUT", "LIGHT", "o")], []),
    ("J1", "Détecteurs de fuite", "deux paires de fils nus", 6, 1, [("F1", "LEAK1", "x"), ("F2", "LEAK2", "x"), ("GND", "GND", "x")], []),
    ("U12", "Émetteur du sondeur", "à concevoir : transformateur et pastille", 6, 2, [("IN", "PING", "i"), ("VM", "VBAT", "p"), ("GND", "GND", "x")], []),
    ("D1", "Feu du mât", "diode et sa résistance", 4, 3, [("A", "LED", "x"), ("K", "GND", "x")], []),
    ("AE1", "Antenne LTE", "dans le mât", 5, 3, [("A", "ANT_LTE", "x")], []),
    ("AE2", "Antenne GPS", "dans le mât", 6, 3, [("A", "ANT_GPS", "x")], []),
]
NOTES = ["OpenSearen : schéma au niveau des modules. Rien n'a été câblé ni mesuré. Tensions lues sur les fiches des fabricants (voir hardware/README.md).",
         "Les 18 piles sont en une seule série : même vides (1 V par pile, moins la chute sous charge), elles restent au-dessus des 6,5 V du DRV8871 et des 5,3 V du régulateur.",
         "En trois groupes de 6, un groupe passait sous 6,5 V dès le premier quart de sa capacité. Le logiciel arrête de plonger à 18 V. Broches de la carte principale : pas encore attribuées."]

W, PITCH, PIN, FONT = 40.64, 2.54, 5.08, "(effects (font (size 1.27 1.27)))"
def uid(): return str(uuid.uuid4())
def height(left, right): return (max(len(left), len(right), 2) + 3) * PITCH

def lib_symbol(ref, name, left, right):
    h = height(left, right); top = h / 2
    pins = ""
    for side, group in ((-1, left), (1, right)):
        for i, (pname, _, kind) in enumerate(group):
            y = top - (i + 2) * PITCH
            pins += f'(pin {KIND[kind]} line (at {side * (W / 2 + PIN):.2f} {y:.2f} {0 if side < 0 else 180}) (length {PIN}) (name "{pname}" {FONT}) (number "{"L" if side < 0 else "R"}{i + 1}" (effects (font (size 1.0 1.0)))))\n'
    hidden = lambda key: f'(property "{key}" "" (at 0 0 0) (hide yes) {FONT})'
    return f'''(symbol "opensearen:{ref}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
  (property "Reference" "{ref.rstrip("0123456789")}" (at 0 {top + 2.54:.2f} 0) {FONT}) (property "Value" "{name}" (at 0 {top - 1.9:.2f} 0) {FONT})
  {hidden("Footprint")} {hidden("Datasheet")} {hidden("Description")}
  (symbol "{ref}_1_1" (rectangle (start {-W / 2:.2f} {top:.2f}) (end {W / 2:.2f} {-top:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))
{pins}))'''

def build():
    root, lib, body = uid(), "", ""
    col_x = lambda c: 45 + c * 76.2
    rows = {}
    for ref, name, note, c, r, left, right in MODULES: rows[r] = max(rows.get(r, 0), height(left, right))
    row_y, y = {}, 40
    for r in sorted(rows): row_y[r] = round((y + rows[r] / 2) / 2.54) * 2.54; y += rows[r] + 22
    for ref, name, note, c, r, left, right in MODULES:
        lib += lib_symbol(ref, name, left, right)
        x, yy, h = round(col_x(c) / 2.54) * 2.54, row_y[r], height(left, right)
        pins = "".join(f'(pin "{s}{i + 1}" (uuid "{uid()}"))' for s, g in (("L", left), ("R", right)) for i in range(len(g)))
        hidden = lambda key: f'(property "{key}" "" (at {x:.2f} {yy:.2f} 0) (hide yes) {FONT})'
        body += f'''(symbol (lib_id "opensearen:{ref}") (at {x:.2f} {yy:.2f} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{uid()}")
  (property "Reference" "{ref}" (at {x:.2f} {yy - h / 2 - 2.54:.2f} 0) {FONT}) (property "Value" "{name}" (at {x:.2f} {yy - h / 2 + 1.9:.2f} 0) {FONT})
  {hidden("Footprint")} {hidden("Datasheet")} {hidden("Description")} {pins}
  (instances (project "opensearen" (path "/{root}" (reference "{ref}") (unit 1)))))\n'''
        body += f'(text "{note}" (exclude_from_sim no) (at {x:.2f} {yy + h / 2 + 2.6:.2f} 0) (effects (font (size 1.1 1.1) (italic yes))) (uuid "{uid()}"))\n'
        for side, group in ((-1, left), (1, right)):
            for i, (_, net, _) in enumerate(group):
                px, py = x + side * (W / 2 + PIN), yy - (h / 2 - (i + 2) * PITCH)
                body += f'(label "{net}" (at {px:.2f} {py:.2f} {180 if side < 0 else 0}) (effects (font (size 1.1 1.1)) (justify {"right" if side < 0 else "left"} bottom)) (uuid "{uid()}"))\n'
    for i, line in enumerate(NOTES):
        body += f'(text "{line}" (exclude_from_sim no) (at 30 {y + 4 + 5 * i:.2f} 0) (effects (font (size {1.8 if i == 0 else 1.4} {1.8 if i == 0 else 1.4})) (justify left)) (uuid "{uid()}"))\n'
    return f'''(kicad_sch (version 20260101) (generator "opensearen") (generator_version "10.0") (uuid "{root}") (paper "A2")
(title_block (title "OpenSearen : électronique du flotteur") (rev "0") (comment 1 "Schéma au niveau des modules, produit par hardware/schematic.py"))
(lib_symbols
{lib})
{body}(sheet_instances (path "/" (page "1")))
(embedded_fonts no))
'''

if __name__ == "__main__":
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "electronics")
    open(os.path.join(folder, "opensearen.kicad_sch"), "w", encoding="utf-8").write(build())
    # la bibliothèque du projet : les mêmes boîtes, pour que KiCad les retrouve
    symbols = "".join(lib_symbol(m[0], m[1], m[5], m[6]).replace('"opensearen:', '"') for m in MODULES)
    open(os.path.join(folder, "opensearen.kicad_sym"), "w", encoding="utf-8").write(f'(kicad_symbol_lib (version 20241209) (generator "opensearen") (generator_version "9.0")\n{symbols})\n')
    open(os.path.join(folder, "sym-lib-table"), "w", encoding="utf-8").write('(sym_lib_table\n  (version 7)\n  (lib (name "opensearen")(type "KiCad")(uri "${KIPRJMOD}/opensearen.kicad_sym")(options "")(descr "Modules du flotteur"))\n)\n')
    project = os.path.join(folder, "opensearen.kicad_pro")
    if not os.path.exists(project): open(project, "w", encoding="utf-8").write('{\n  "meta": { "filename": "opensearen.kicad_pro", "version": 3 }\n}\n')
    print("hardware/electronics/opensearen.kicad_sch écrit :", len(MODULES), "modules,", len({n for m in MODULES for g in m[5:7] for _, n, _ in g}), "fils")
