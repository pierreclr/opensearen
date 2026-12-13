"""Budget d'une journée de mission : données produites, temps d'envoi, énergie, autonomie.

Répond à la question « le matériel suffit-il ? » selon le rythme d'écoute et le nombre d'extraits par jour.
Toutes les consommations sont des estimations à remplacer par des mesures sur les vraies cartes.
Pour l'énergie, le bilan de référence est désormais celui du flotteur simulé, qui compte aussi le vérin et la veille :
`cargo run --release -p float-twin --bin budget` dans rust/. Ce fichier reste la référence pour les volumes de données.
Usage : python3 hardware/mission.py [plongées par jour]
"""
import sys

DIVES = int(sys.argv[1]) if len(sys.argv) > 1 else 4      # plongées par jour, donc autant de remontées
BATTERY_WH = 190.0                                        # énergie utile de 18 piles D, rendement des régulateurs compris (estimée)
SAMPLE_RATE, BYTES, LOSSLESS = 96000, 2, 0.55             # mesures par seconde, octets par mesure, taux de compression sans perte (estimé)
CLIP_S = 5.0                                              # durée d'un extrait, en secondes
UPLINK_BPS = 100e3                                        # débit montant réaliste en LTE-M (estimé ; 375 kbit/s au mieux)
P_SLEEP, P_LISTEN, P_LISTEN_LOW, P_MODEM, P_GPS = 0.002, 0.30, 0.05, 0.8, 0.15   # watts : veille, écoute sur l'ESP32, écoute sur une carte sobre dédiée, envoi, GPS
E_DIVE = 12.0 * 40 * 1.5 / 3600                           # Wh par plongée : vérin à 12 W, 40 s par course, une course et demie par cycle
SURFACE_OVERHEAD_S = 60.0                                 # GPS et accroche du réseau à chaque remontée
SMALL = {"état": 60, "profil": 4000, "détection": 120, "vignette": 2000}        # octets par message

clip_bytes = SAMPLE_RATE * BYTES * CLIP_S * LOSSLESS
raw_hour = SAMPLE_RATE * BYTES * 3600

def day(listen_fraction, detections, clips_sent, low_power=False):
    """Une journée : (Mo envoyés, minutes d'envoi, Wh consommés, jours d'autonomie, Go écrits sur la carte)."""
    small = DIVES * (SMALL["état"] + SMALL["profil"]) + detections * (SMALL["détection"] + SMALL["vignette"])
    sent = small + clips_sent * clip_bytes
    airtime = sent * 8 / UPLINK_BPS + DIVES * SURFACE_OVERHEAD_S
    energy = (24 * P_SLEEP + 24 * listen_fraction * (P_LISTEN_LOW if low_power else P_LISTEN) + DIVES * E_DIVE
              + airtime / 3600 * P_MODEM + DIVES * SURFACE_OVERHEAD_S / 3600 * P_GPS)
    stored = detections * clip_bytes
    return sent / 1e6, airtime / 60, energy, BATTERY_WH / energy, stored / 1e9

if __name__ == "__main__":
    print(f"Un extrait de {CLIP_S:.0f} s : {clip_bytes / 1e3:.0f} ko compressé. Une heure de son brut : {raw_hour / 1e6:.0f} Mo. {DIVES} plongées par jour.\n")
    print(f"{'écoute':22}{'détections':>11}{'extraits envoyés':>18}{'Mo/jour':>9}{'envoi':>10}{'Wh/jour':>9}{'autonomie':>11}{'carte':>10}")
    cases = [("en continu", 1.0, False), ("10 min par heure", 1 / 6, False), ("en continu, carte sobre", 1.0, True)]
    for label, fraction, low in cases:
        for detections, sent in ((20, 20), (100, 20), (500, 20), (500, 500)):
            mb, minutes, wh, days, gb = day(fraction, detections, sent, low)
            print(f"{label:22}{detections:>11}{sent:>18}{mb:>9.1f}{minutes:>7.0f} min{wh:>9.1f}{days:>8.0f} j{gb * 1000:>7.0f} Mo")
        print()
