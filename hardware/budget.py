"""Bilan de masse et de flottabilité du flotteur, version 4 (coque de 110 mm, vérin électrique, tube plongeur).

Chaque pièce : masse (kg), volume déplacé dans l'eau (litres, 0 si elle est à l'intérieur),
hauteur de son centre au-dessus du bas du tube (m). Presque toutes les masses sont estimées :
à remplacer par une pesée dès que la pièce est achetée.
Usage : python3 hardware/budget.py [nombre de piles] [longueur du tube en m] [nombre d'anneaux de renfort]
"""
import math, sys

CELLS = int(sys.argv[1]) if len(sys.argv) > 1 else 18
LENGTH = float(sys.argv[2]) if len(sys.argv) > 2 else 0.85
RINGS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
TUBE_OD, TUBE_WALL, PVC_DENSITY = 0.110, 0.0066, 1400     # tube 110 x 6,6, classe 16 ; PVC rigide environ 1,4
CELL_MASS = 0.140                                         # pile D : 133 à 148 g selon la marque
PLUNGER_OD, STUB = 0.032, 0.040                           # tube plongeur de 32 ; 40 mm dépassent toujours sous le fond
NEUTRAL = 0.060                                           # litres sortis à l'équilibre, sur 0,160
BALLAST_HEIGHT = 0.040                                    # lest autour du raccord, au fond
WATERS = {"lac (eau douce, 10 °C)": 999.7, "Méditerranée": 1028.0, "Manche": 1026.5}

section = math.pi * (TUBE_OD / 2) ** 2
wall_section = section - math.pi * (TUBE_OD / 2 - TUBE_WALL) ** 2
plunger_section = math.pi * (PLUNGER_OD / 2) ** 2
ring_volume = math.pi * (0.062 ** 2 - 0.055 ** 2) * 0.128  # manchon de 110 : 128 mm de long, paroi de 7 mm (estimée)
top = LENGTH
stack = CELLS / 3 * 0.064                                 # trois colonnes de piles autour du plongeur et de la tige

# (nom, masse kg, volume déplacé L, hauteur du centre m, origine du chiffre)
parts = [
    ("tube de coque", wall_section * LENGTH * PVC_DENSITY, section * LENGTH * 1000, LENGTH / 2, "calculée"),
    ("bouchon du bas", 0.35, 0.31, 0.02, "estimée"),
    (f"anneaux de renfort ({RINGS} manchons)", RINGS * ring_volume * PVC_DENSITY, RINGS * ring_volume * 1000, LENGTH / 2, "calculée, paroi estimée"),
    ("traversée et raccord à compression", 0.25, 0.03, 0.04, "estimée"),
    ("tube plongeur plein de résine, hydrophone", 0.48, plunger_section * STUB * 1000 + NEUTRAL, -0.06, "calculée"),
    ("vérin électrique, course 200 mm", 1.00, 0, 0.51, "estimée, à peser"),
    ("piles", CELLS * CELL_MASS, 0, 0.120 + stack / 2, "fiches fabricants"),
    ("châssis, plaques, câblage", 0.30, 0, 0.45, "estimée"),
    ("cartes, capteurs intérieurs", 0.18, 0, 0.80, "estimée"),
    ("raccord union de 110", 0.90, 0.87, top + 0.02, "estimée"),
    ("manchette et réductions du haut", 0.72, 1.45, top + 0.09, "estimée"),
    ("mât, antennes, feu", 0.11, 0.14, top + 0.28, "estimée"),
]
mass = sum(p[1] for p in parts)
volume = sum(p[2] for p in parts)

def balance(rho):
    """Lest, masse totale et marge de stabilité (m) dans une eau de masse volumique rho."""
    ballast = rho * volume / 1000 - mass                  # le lest est à l'intérieur : il ne déplace rien
    total = mass + ballast
    gravity = (sum(p[1] * p[3] for p in parts) + ballast * BALLAST_HEIGHT) / total
    buoyancy = sum(p[2] * p[3] for p in parts) / volume
    return ballast, total, buoyancy - gravity

if __name__ == "__main__":
    print(f"{CELLS} piles, tube de {LENGTH:.2f} m, {RINGS} anneaux\n")
    print(f"{'pièce':46}{'masse':>8}{'volume':>9}  origine")
    for name, m, v, z, origin in parts:
        print(f"{name:46}{m:7.2f} kg{v:7.2f} L  {origin}")
    print(f"{'total sans lest':46}{mass:7.2f} kg{volume:7.2f} L\n")
    for water, rho in WATERS.items():
        ballast, total, margin = balance(rho)
        verdict = "il flotte droit" if margin > 0.05 else "INSTABLE ou trop juste"
        print(f"{water:24} lest {ballast * 1000:5.0f} g, masse totale {total:5.2f} kg, centre de poussée {100 * margin:4.1f} cm au-dessus du centre de gravité : {verdict}")
