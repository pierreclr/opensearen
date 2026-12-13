"""Coût des pièces d'un prototype, en euros TTC.

Chaque ligne dit d'où vient son prix. « relevé » : prix lu chez un vendeur (date et vendeur dans la source).
« estimé » : aucun prix relevé, fourchette donnée à la main, à remplacer.
Les prix en dollars sont convertis au cours de référence BCE du 11/12/2026, hors port et hors taxes d'import.
Usage : python3 hardware/cost.py
"""
USD = 1 / 1.0820                                          # un dollar en euros (BCE, 11/12/2026)
SHOP = "connexion-pression.com, 13/12/2026"

# (groupe, pièce, bas, haut, état, source)
items = [
    ("Coque", "tube PVC pression 110, classe 16, 1 m (coque 850 mm et manchette 125 mm)", 37.56, 37.56, "relevé", SHOP),
    ("Coque", "bouchon de 110", 13.22, 13.22, "relevé", SHOP),
    ("Coque", "union 3 pièces de 110, classe 16", 55.46, 55.46, "relevé", SHOP),
    ("Coque", "3 manchons de 110 servant d'anneaux de renfort", 39.99, 39.99, "relevé", SHOP),
    ("Coque", "réductions 110 x 50 et 50 x 25", 16.81, 16.81, "relevé", SHOP),
    ("Coque", "mât : tube de 25, 1 m, et son bouchon", 5.16, 5.16, "relevé", SHOP),
    ("Coque", "colle PVC et décapant", 10, 25, "estimé", "vendus par le même site, prix non relevé"),
    ("Plongeur", "traversée de réservoir de 32", 12.70, 12.70, "relevé", SHOP),
    ("Plongeur", "raccord à compression de 32", 6.30, 6.30, "relevé", SHOP),
    ("Plongeur", "tube de 32, 1 m", 4.21, 4.21, "relevé", SHOP),
    ("Plongeur", "second joint, racleur, graisse silicone", 5, 20, "estimé", "pièces non choisies"),
    ("Plongeur", "résine de remplissage", 10, 25, "estimé", "non choisie"),
    ("Plongeur", "vérin électrique 1500 N", 44 * USD, 52 * USD, "relevé", "44 à 52 $ relevés en course de 300 mm"),
    ("Énergie", "20 piles alcalines D (18 utilisées)", 24.50, 33.47, "relevé", "Varta Industrial par 20 : placedespiles.fr et bestpiles.fr, 13/12/2026"),
    ("Énergie", "lest en plomb, environ 1,5 kg", 5, 15, "estimé", "non relevé"),
    ("Énergie", "contacts, ressorts, tiges, visserie", 10, 25, "estimé", "quincaillerie"),
    ("Électronique", "carte LilyGO T-SIM7080G-S3", 41.64, 41.64, "relevé", "OpenELAB"),
    ("Électronique", "régulateur Pololu D24V22F5", 18.95 * USD, 18.95 * USD, "relevé", "18,95 $"),
    ("Électronique", "commande du vérin Adafruit DRV8871", 7.50 * USD, 7.50 * USD, "relevé", "7,50 $"),
    ("Électronique", "module audio PCM1808", 3 * USD, 16 * USD, "relevé", "3 à 16 $"),
    ("Électronique", "antennes Molex 146234", 4, 7, "relevé", "4 à 7 €"),
    ("Électronique", "carte mémoire, carte de commutation des piles, connecteurs, fils", 20, 45, "estimé", "à concevoir"),
    ("Capteurs", "capteur de pression MS5837", 19 * USD, 19 * USD, "relevé", "environ 19 $"),
    ("Capteurs", "hydrophone Man Alive Audio, câble de 3 m", 79.99, 79.99, "relevé", "manaliveaudio.com, 13/12/2026 : 79,99 à 109,99 € selon la version ; prix de la version 3 m supposé être le plus bas"),
    ("Capteurs", "préamplificateur à haute impédance pour l'hydrophone", 5, 20, "estimé", "à concevoir : l'hydrophone est une pastille sans amplification"),
    ("Capteurs", "température, lumière, baromètre, détecteurs de fuite, pastille du sondeur", 20, 60, "estimé", "modèles non choisis"),
    ("Pièces imprimées", "cale, berceaux, plaque d'accroche, support des cartes", 5, 15, "estimé", "matière seule, imprimante disponible"),
]

def total(state=None):
    rows = [i for i in items if state in (None, i[4])]
    return sum(i[2] for i in rows), sum(i[3] for i in rows)

def groups():
    names = list(dict.fromkeys(i[0] for i in items))
    return [(n, sum(i[2] for i in items if i[0] == n), sum(i[3] for i in items if i[0] == n)) for n in names]

def euros(low, high):
    return f"{low:.0f} €" if round(low) == round(high) else f"{low:.0f} à {high:.0f} €"

if __name__ == "__main__":
    for group, name, low, high, state, source in items:
        print(f"{group:17}{name:78}{euros(low, high):>14}  {state:7} {source}")
    print()
    for name, low, high in groups():
        print(f"{name:17}{euros(low, high):>14}")
    print(f"\nRelevé chez un vendeur : {euros(*total('relevé'))}\nEstimé, à sourcer      : {euros(*total('estimé'))}\nTotal des pièces       : {euros(*total())}")
    low, high = [i for i in items if i[1].startswith('20 piles')][0][2:4]
    print(f"\nPiles : {low / 20:.2f} à {high / 20:.2f} € pièce, soit {low / 20 * 18:.0f} à {high / 20 * 18:.0f} € les 18 d'un rechargement.")
