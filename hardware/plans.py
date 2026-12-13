"""Dossier de plans du flotteur, version 4 : coupe à l'échelle, sections, liste de coupe et calculs.

Tout part des cotes ci-dessous ; lancer `python3 hardware/plans.py` réécrit docs/plans.html.
Cotes en millimètres, z compté depuis le bas du tube de coque. Les mêmes cotes sont dans docs/model.js.
"""
import math, os
import budget

# ---------------------------------------------------------------- cotes
T, OD, WALL = 850.0, 110.0, 6.6                            # tube de coque, classe 16
BORE = OD - 2 * WALL
CX = 14.0                                                  # axe du plongeur et de la tige du vérin, décalé
PLUNGER_OD, PLUNGER_LEN, STUB, STROKE_ML = 32.0, 370.0, 40.0, 160.0
CELL_D, CELL_PITCH, STAGES, CELL_R, CELL_Z = 34.2, 64.0, 6, 29.8, 120.0
CELL_ANGLES = (100, 180, 260)
ACT_TUBE, ACT_MOTOR, ACT_W, ACT_H = 35.0, 40.0, 75.0, 40.0  # vérin : tube de tige, moteur, tête
ACT_Z0, ACT_Z1, HEAD_Z, MOTOR_Z = 345.0, 670.0, 640.0, 540.0
NUT_R = 31.0                                               # écrou du raccord à compression (estimé)
RINGS, RING_LEN = (243.0, 425.0, 607.0), 128.0
E_SHORT, E_LONG, NU, SEA, G = 3000.0, 1500.0, 0.38, 1028.0, 9.81

# ---------------------------------------------------------------- calculs
area = math.pi * (PLUNGER_OD / 2) ** 2                     # mm2
stroke = STROKE_ML * 1000 / area                           # mm
neutral = budget.NEUTRAL * 1e6 / area
def depth(pressure_mpa): return pressure_mpa * 1e6 / (SEA * G)
def plain(wall, modulus):                                  # tube long sans renfort
    return 2 * modulus / (1 - NU ** 2) * (wall / (OD - wall)) ** 3
def ringed(wall, modulus, span):                           # tube court entre deux anneaux (Windenburg et Trilling)
    d = OD - wall; k = wall / d
    return 2.42 * modulus / (1 - NU ** 2) ** 0.75 * k ** 2.5 / (span / d - 0.45 * k ** 0.5)
span = RINGS[1] - RINGS[0]
def force(m): return SEA * G * m * area / 1e6 / G          # kg de poussée de l'eau sur le plongeur
cells = [(CELL_R * math.cos(math.radians(a)), CELL_R * math.sin(math.radians(a))) for a in CELL_ANGLES]
def fits(bore):
    """Jeux en mm, dans un alésage donné : piles contre la paroi, entre elles, contre le plongeur, contre la tige du vérin ; tête du vérin ; écrou."""
    r = bore / 2
    return [("piles contre la paroi", r - CELL_R - CELL_D / 2),
            ("piles entre elles", min(math.dist(a, b) for a in cells for b in cells if a != b) - CELL_D),
            ("piles contre le plongeur", min(math.dist(c, (CX, 0)) for c in cells) - CELL_D / 2 - PLUNGER_OD / 2),
            ("piles contre le tube du vérin", min(math.dist(c, (CX, 0)) for c in cells) - CELL_D / 2 - ACT_TUBE / 2),
            ("coin de la tête du vérin contre la paroi", r - math.hypot(CX - ACT_W + ACT_TUBE / 2, ACT_H / 2)),
            ("écrou du raccord contre la paroi", r - CX - NUT_R)]

# ---------------------------------------------------------------- dessin
K = 0.6                                                    # pixels par millimètre pour la coupe
def X(x): return 190 + x * K
def Z(z): return 60 + (T + 424 - z) * K
def rect(x0, x1, z0, z1, fill, extra=""): return f'<rect x="{X(x0):.1f}" y="{Z(z1):.1f}" width="{(x1 - x0) * K:.1f}" height="{(z1 - z0) * K:.1f}" fill="{fill}" {extra}/>'
def both(r0, r1, z0, z1, fill): return rect(-r1, -r0, z0, z1, fill) + rect(r0, r1, z0, z1, fill)
def level(z, text): return f'<line x1="{X(84)}" y1="{Z(z):.1f}" x2="{X(140)}" y2="{Z(z):.1f}" class="dim"/><text x="{X(146)}" y="{Z(z) + 4:.1f}">{text}</text>'
PVC, PVC2, DARK, CELL, PRINT, STEEL = "#b0b6c0", "#8f97a6", "#464c5a", "#d6a03a", "#f0aa5a", "#c6c8ce"
pz = -STUB - neutral
cut = [both(BORE / 2, 55, 0, T, PVC), rect(-62, 62, -14, -2, PVC2), both(55, 62, -2, 61, PVC2)]
cut += [both(55, 62, z - RING_LEN / 2, z + RING_LEN / 2, PVC2) for z in RINGS]
cut += [both(55, 65, T - 61, T + 6, PVC2), both(65, 78, T - 26, T + 40, "#78808e"), both(55, 65, T + 10, T + 71, PVC2), both(BORE / 2, 55, T + 10, T + 135, PVC), both(55, 62, T + 74, T + 135, PVC2),
        both(12.5, 62, T + 135, T + 147, PVC2), both(12.5, 25, T + 147, T + 178, PVC2), both(9.7, 12.5, T + 147, T + 412, "#ec8030"), rect(-15, 15, T + 406, T + 424, "#fad650")]
cut += [rect(CX - 31, CX + 31, -30, -16, PVC2), rect(CX - 22, CX + 22, -34, 22, PVC2), rect(CX - 31, CX + 31, 0, 9, PVC2), rect(CX - 25, CX + 25, 22, 82, "#646c7c"), rect(CX - 31, CX + 31, 82, 110, "#646c7c")]
cut += [rect(CX - 16, CX + 16, pz, pz + PLUNGER_LEN, "#fff", 'stroke="#7d8696" stroke-width="2"'), rect(CX - 13.6, CX + 13.6, pz, pz + PLUNGER_LEN - 45, "#78644f"), rect(CX - 12.5, CX + 12.5, pz - 54, pz - 8, "#22242a"), rect(CX - 5, CX + 5, pz - 8, pz, "#22242a"),
        rect(CX - 19, CX - 16, 30, 36, "#dc3c3c"), rect(CX + 16, CX + 19, 30, 36, "#dc3c3c"), rect(CX - 19, CX - 16, 92, 98, "#dc3c3c"), rect(CX + 16, CX + 19, 92, 98, "#dc3c3c")]
cut += [rect(CX - 5, CX + 5, pz + PLUNGER_LEN - 30, ACT_Z0, STEEL), rect(CX - ACT_TUBE / 2, CX + ACT_TUBE / 2, ACT_Z0, ACT_Z1, DARK), rect(CX - ACT_W + ACT_TUBE / 2, CX - ACT_TUBE / 2, MOTOR_Z, HEAD_Z, DARK),
        rect(CX - ACT_W + ACT_TUBE / 2, CX + ACT_TUBE / 2, HEAD_Z, ACT_Z1, DARK), rect(CX - 8, CX + 8, ACT_Z1, 690, DARK), rect(-46, 46, 690, 698, PRINT), rect(CX - 30, CX - 16.6, 112, 119, PRINT), rect(CX + 16.6, CX + 30, 112, 119, PRINT)]
cut += [rect(-CELL_R - CELL_D / 2, -CELL_R + CELL_D / 2, CELL_Z + CELL_PITCH * s, CELL_Z + CELL_PITCH * s + 58, CELL) for s in range(STAGES)]
cut += [rect(-46, -20, 10, 70, "#787c86"), rect(-30, 30, 705, 881, "#24704c"), rect(CX - 4, CX + 4, T + 100, T + 108, STEEL)]
levels = [(T + 424, f"sommet du mât : {T + 424:.0f}"), (T + 147, f"pied du mât : {T + 147:.0f}"), (T, f"haut du tube de coque : {T:.0f}"), (795, "cartes : 705 à 881"), (690, "plaque d'accroche du vérin : 690"),
          (ACT_Z1 - 40, f"vérin : {ACT_Z0:.0f} à {ACT_Z1:.0f}"), (504, f"piles : {CELL_Z:.0f} à 504, six étages"), (110, "haut du raccord à compression : 110"), (0, "bas du tube de coque : 0"),
          (pz, f"bout du plongeur à l'équilibre : {pz:.0f}"), (-STUB - stroke, f"plongeur sorti à fond : {-STUB - stroke:.0f}, hydrophone 54 mm plus bas")]
cut += [level(z, t) for z, t in levels] + [f'<line x1="{X(CX)}" y1="{Z(T - 100):.1f}" x2="{X(CX)}" y2="{Z(-STUB - stroke - 20):.1f}" class="axis"/>', f'<line x1="{X(0)}" y1="{Z(T + 440):.1f}" x2="{X(0)}" y2="{Z(-40):.1f}" class="axis"/>']
height = Z(-STUB - stroke - 54) + 40

def section(title, shapes):                                 # section en travers, 2 pixels par millimètre
    c = lambda x, y, r, fill, extra="": f'<circle cx="{130 + 2 * x:.1f}" cy="{130 - 2 * y:.1f}" r="{2 * r:.1f}" fill="{fill}" {extra}/>'
    body = c(0, 0, 55, PVC) + c(0, 0, BORE / 2, "#fff") + c(0, 0, 93.8 / 2, "none", 'stroke="#c33" stroke-dasharray="4 3"')
    for s in shapes: body += c(*s) if s[0] != "rect" else f'<rect x="{130 + 2 * s[1]:.1f}" y="{130 - 2 * s[4]:.1f}" width="{2 * (s[2] - s[1]):.1f}" height="{2 * (s[4] - s[3]):.1f}" rx="6" fill="{s[5]}"/>'
    return f'<figure><svg viewBox="0 0 260 260" width="260" height="260">{body}</svg><figcaption>{title}</figcaption></figure>'
rods = [(CX, 36, 2.5, STEEL), (CX, -36, 2.5, STEEL)]
sec_a = section("Section A, à z = 300 : trois piles autour du plongeur", [(x, y, CELL_D / 2, CELL) for x, y in cells] + [(CX, 0, 16, "#dfe3ea", 'stroke="#7d8696"')] + rods)
sec_b = section("Section B, à z = 450 : trois piles autour du tube du vérin", [(x, y, CELL_D / 2, CELL) for x, y in cells] + [(CX, 0, ACT_TUBE / 2, DARK)] + rods)
sec_c = section("Section C, à z = 655 : tête du vérin", [("rect", CX - ACT_W + ACT_TUBE / 2, CX + ACT_TUBE / 2, -ACT_H / 2, ACT_H / 2, DARK)] + rods)

# ---------------------------------------------------------------- tableaux
def table(head, rows): return "<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"
fr = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
hull = table(["Paroi du tube de 110", "Classe", "Alésage", "Écrasement, sans anneau", "Profondeur, sans anneau", "Écrasement, anneaux tous les 18 cm", "Profondeur, avec anneaux"],
    [[f"{fr(w)} mm", c, f"{fr(OD - 2 * w)} mm", f"{plain(w, E_SHORT) * 10:.0f} bars", f"{depth(plain(w, E_LONG) / 3):.0f} m", f"{ringed(w, E_SHORT, span) * 10:.0f} bars", f"{depth(ringed(w, E_LONG, span) / 3):.0f} m"] for w, c in ((6.6, 16), (8.1, 20), (10.0, 25))])
plunger = table(["Profondeur", "Poussée de l'eau sur le plongeur", "Part de la force du vérin (150 kg)"], [[f"{m} m", f"{fr(force(m))} kg", f"{force(m) / 150 * 100:.0f} %"] for m in (10, 30, 60, 80)])
room = table(["Jeu", "Tube classe 16 (alésage 96,8)", "Tube classe 20 (alésage 93,8)"], [[a[0], f"{fr(a[1])} mm", f"{fr(b[1])} mm" + (" : à arrondir" if b[1] < 0 else "")] for a, b in zip(fits(BORE), fits(93.8))])
cuts = table(["Tube", "Longueur", "Pièce"], [["110, classe 16", f"{T:.0f} mm", "coque"], ["110, classe 16", "125 mm", "manchette du chapeau"], ["32, classe 16", f"{PLUNGER_LEN:.0f} mm", "plongeur"], ["25, classe 25", "265 mm", "mât"]])
masses = table(["Pièce", "Masse", "Volume déplacé", "Origine"], [[n, f"{fr(m, 2)} kg", f"{fr(v, 2)} L", o] for n, m, v, z, o in budget.parts] + [["<b>Total sans lest</b>", f"<b>{fr(budget.mass, 2)} kg</b>", f"<b>{fr(budget.volume, 2)} L</b>", ""]])
floats = table(["Eau", "Lest", "Masse totale", "Marge de stabilité"], [[w, f"{fr(b, 2)} kg", f"{fr(t, 2)} kg", f"{fr(100 * m)} cm"] for w, (b, t, m) in ((w, budget.balance(r)) for w, r in budget.WATERS.items())])
printed = table(["Pièce imprimée", "Rôle", "Cote qui compte"], [
    ["Cale du bas", "repose sur l'écrou du raccord, guide le plongeur, porte les ressorts des piles", "trou de 33 mm à 14 mm du centre"],
    ["Deux berceaux de piles", "tiennent les trois colonnes et centrent le bloc dans le tube", "diamètre extérieur 96 mm, trois logements de 34,6 mm"],
    ["Plaque d'accroche et support des cartes", "suspend le vérin par son œillet et renvoie sa poussée aux tiges", "chape à 14 mm du centre, à la verticale du trou de la cale du bas"]])

html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>Flotteur : plans, version 4</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
body {{ margin:0; background:#f6f5f1; color:#1d1d1f; font:14px/1.5 -apple-system, system-ui, sans-serif; }} main {{ max-width:1100px; margin:0 auto; padding:18px; }}
h1 {{ font-size:20px; margin:0 0 4px; }} h2 {{ font-size:16px; margin:26px 0 8px; }} .sub {{ color:#6b6b70; margin:0 0 14px; }} .card {{ background:#fff; border:1px solid #d9d7d0; border-radius:10px; padding:14px; overflow:auto; }}
table {{ border-collapse:collapse; width:100%; }} th, td {{ text-align:left; padding:5px 10px; border-bottom:1px solid #e6e4de; vertical-align:top; }} th {{ font-size:12px; color:#6b6b70; }}
svg text {{ font:12px -apple-system, system-ui, sans-serif; fill:#222; }} .dim {{ stroke:#888; stroke-width:1; }} .axis {{ stroke:#c33; stroke-width:1; stroke-dasharray:8 4 2 4; }}
.row {{ display:flex; gap:18px; flex-wrap:wrap; align-items:flex-start; }} figure {{ margin:0; }} figcaption {{ font-size:12px; color:#6b6b70; max-width:260px; }} li {{ margin:3px 0; }}
</style></head><body><main>
<h1>Flotteur, version 4 : plans et calculs</h1>
<p class="sub">Coque de 110 mm, vérin électrique du commerce, tube plongeur de 32 mm coulissant dans un raccord à compression, 18 piles D. Page produite par <code>python3 hardware/plans.py</code>. Presque toutes les cotes des pièces du commerce sont à vérifier pièce en main.</p>
<h2>Coupe à l'échelle et sections</h2>
<div class="card row"><svg viewBox="0 0 560 {height:.0f}" width="560" height="{height:.0f}">{"".join(cut)}</svg>
<div>{sec_a}{sec_b}{sec_c}<p class="sub">Le cercle rouge en pointillés est l'alésage d'un tube de classe 20 (93,8 mm).<br>Les axes rouges de la coupe sont celui de la coque et celui du plongeur, décalé de {CX:.0f} mm.</p></div></div>
<h2>Liste de coupe</h2><div class="card">{cuts}<p class="sub">Coupes d'équerre, ébavurées, à 1 mm près. Le bout bas du plongeur est chanfreiné.</p></div>
<h2>Tenue de la coque à l'écrasement</h2><div class="card">{hull}<p class="sub">PVC rigide : module de {E_SHORT:.0f} MPa, {E_LONG:.0f} MPa sous charge longue ; les profondeurs gardent une marge de 3 sur la valeur longue durée. La formule avec anneaux suppose des anneaux parfaitement rigides, ce que des manchons collés ne sont pas tout à fait : à confirmer par l'essai de la coque vide au bout d'une corde. Au-delà de 12,5 MPa dans la paroi, c'est la résistance du PVC qui limite, pas l'écrasement.</p></div>
<h2>Plongeur</h2><div class="card"><p>Section de {area:.0f} mm² : {fr(stroke, 0)} mm de course pour {STROKE_ML:.0f} ml. À l'équilibre il dépasse de {fr(STUB + neutral, 0)} mm sous le bas du tube, à fond de {fr(STUB + stroke, 0)} mm.</p>{plunger}</div>
<h2>Ce qui rentre dans le tube</h2><div class="card">{room}<p class="sub">Cotes du vérin et de l'écrou du raccord estimées. Un jeu négatif veut dire qu'il faut un coin arrondi ou une autre disposition.</p></div>
<h2>Alignement du vérin et du plongeur</h2><div class="card"><ul>
<li>Le plongeur est guidé par le raccord à compression, puis par la cale du bas : c'est lui qui donne l'axe.</li>
<li>Le vérin est suspendu par son œillet du haut. Il pend comme un fil à plomb et se place seul au-dessus du plongeur.</li>
<li>La tige et le plongeur sont reliés par un axe de 6 mm avec un millimètre de jeu : le vérin pousse et tire, sans jamais forcer de côté.</li>
<li>Les pièces imprimées n'ont donc qu'une cote à respecter : le décalage de {CX:.0f} mm, au millimètre près.</li></ul>{printed}</div>
<h2>Masses et flottabilité</h2><div class="card">{masses}<br>{floats}<p class="sub">Le lest est à l'intérieur, autour du raccord. La marge de stabilité est la distance entre le centre de poussée et le centre de gravité : il faut plus de 5 cm.</p></div>
<h2>Ce qui reste à vérifier, dans l'ordre</h2><div class="card"><ol>
<li>Le raccord à compression reste-t-il étanche quand le tube coulisse ? Essai à l'eau, sous 5 bars, cent allers et retours.</li>
<li>Passage intérieur de la traversée de réservoir, tenue en pression, fond du bouchon de 110 plat ou bombé.</li>
<li>Cotes réelles du vérin en course de 200 mm, forme de sa tête, force sous 9 V.</li>
<li>Coque vide au bout d'une corde, avec ses anneaux : 40 m, puis plus bas.</li>
<li>Tête de sonde : tenue de la résine à la pression, portée du sondeur, qualité d'écoute de l'hydrophone, en bassine puis en lac.</li></ol></div>
</main></body></html>"""
if __name__ == "__main__":
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "plans.html"), "w", encoding="utf-8").write(html)
    print("plans.html écrit")
    for (label, a), (_, b) in zip(fits(BORE), fits(93.8)): print(f"  {label:45}{a:6.1f} mm{b:6.1f} mm")
    for w in (6.6, 8.1, 10.0): print(f"  paroi {w} : {plain(w, E_SHORT) * 10:.0f} bars, {depth(plain(w, E_LONG) / 3):.0f} m ; avec anneaux {ringed(w, E_SHORT, span) * 10:.0f} bars, {depth(ringed(w, E_LONG, span) / 3):.0f} m")
    print(f"  course {stroke:.0f} mm ; poussée à 30 m {force(30):.1f} kg, à 60 m {force(60):.1f} kg")
