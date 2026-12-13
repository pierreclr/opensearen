"""Site de présentation du projet, pour trouver les premières personnes et les premières pièces.

`python3 docs/build.py` réécrit docs/index.html. La page intègre les autres pages du dossier (animation du principe,
maquette 3D, mise en mer) dans des cadres : elle montre donc toujours leur dernière version. La coupe et les
chiffres viennent de hardware/plans.py, budget.py et cost.py. Aucune promesse ni date dans le texte : on dit ce qui est calculé,
ce qui est testé, et ce qui reste à prouver.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware"))
import budget, cost, plans, figures, en

fr = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
ballast, total, margin = budget.balance(budget.WATERS["Méditerranée"])
CONTACT = 'Pour participer ou poser une question : <a href="https://github.com/pierreclr/opensearen/issues" style="color:#cfe3f5">ouvrez un ticket sur le dépôt</a>.'                          # adresse à mettre avant de partager la page
li = lambda items: "".join(f"<li>{i}</li>" for i in items)
cards = lambda items: "".join(f'<div class="card"><b>{a}</b>{b}</div>' for a, b in items)
rows = lambda items: "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in items)

measures = [("Son", "hydrophone du commerce", "présence de cétacés, bruit des bateaux", "première version"),
            ("Température", "quelques euros, fiable à 0,1 °C", "canicules marines, couches d'eau", "première version"),
            ("Profondeur du fond", "sondeur fait d'une pastille et de l'hydrophone", "cartes des petits fonds", "première version, portée à mesurer"),
            ("Lumière", "quelques euros", "clarté de l'eau", "première version"),
            ("Salinité", "faisable à bas coût, à environ 1 %", "panaches de rivières, masses d'eau", "en option"),
            ("Acidité, oxygène", "capteurs chers ou qui dérivent", "santé chimique de la mer", "le rêve")]
steps = [("Il plonge sans se propulser.", "Un vérin fait sortir ou rentrer un tube sous la coque. Tube sorti, le flotteur prend plus de place et monte. Tube rentré, il descend. Une fois à sa profondeur, il ne consomme plus rien."),
         ("Il mesure et il écoute.", "Tous les capteurs sont au bout de ce tube, dans l'eau. À chaque plongée : un profil de température et de lumière, la distance au fond, et ce que l'hydrophone a entendu."),
         ("Il remonte et raconte.", "En surface, son mât sort de l'eau : point GPS, puis envoi par le réseau mobile. Trop loin des côtes, il garde tout en mémoire et attend."),
         ("Il dérive, puis on le repêche.", "Il va où le courant le mène. Quand ses piles baissent, il cherche à revenir vers une côte, où quelqu'un du réseau va le chercher, change les piles et le remet à l'eau.")]
machine = ["plonge et remonte selon un programme, entre la surface et 30 m", "rapporte un profil daté et localisé à chaque plongée", "repère les sons, en trace l'empreinte, garde le son complet", "envoie ce qu'elle peut en surface ; le reste revient avec elle",
           "surveille sa santé : piles, fuites, effort du vérin", "en fin de vie, cherche à être repêchée"]
network = ["rassemble les données de tous les flotteurs en une carte ouverte", "sait où est chaque flotteur, ou où il était, et prévoit où il va", "conseille où et quand mettre à l'eau pour couvrir les zones vides",
           "prévient les gens proches quand un flotteur est à repêcher", "donne ses consignes à chaque flotteur quand il a du réseau"]
humans = ["construire un flotteur, seul ou en classe", "le mettre à l'eau, ou financer celui d'un autre", "en repêcher un, le reconditionner, le relancer",
          "améliorer les plans, le code, les capteurs", "utiliser les données : élèves, chercheurs, curieux"]
fleet = [("Répartir", "Un flotteur seul donne une ligne sur la carte. Mis à l'eau depuis des ports différents, à des dates différentes, ils couvrent une côte entière, en toutes saisons."),
         ("Router sans moteur", "Un flotteur ne se propulse pas, mais il choisit sa profondeur, et les courants ne sont pas les mêmes en surface et à 30 m. Il peut donc s'orienter un peu. Le réseau lui dit vers où."),
         ("Rentrer pour être repêché", "Quand ses piles baissent, le flotteur ne cherche plus à mesurer mais à revenir : il prend les courants qui portent vers la côte, puis reste en surface et donne sa position."),
         ("Recommencer", "On le sort de l'eau, on le nettoie, on change les piles et les joints, on le relance. Les mêmes flotteurs servent plusieurs fois ; on compte et on publie ceux qui ne reviennent pas.")]
costs = [(name, cost.euros(low, high), {'Coque': 'tube de 110, bouchon, union, réductions, mât, trois anneaux, colle', 'Plongeur': 'traversée, raccord à compression, tube de 32, joints, résine, vérin', 'Énergie': '20 piles D, lest, contacts et visserie', 'Électronique': 'carte avec modem et GPS, régulateur, commande du vérin, audio, antennes, mémoire', 'Capteurs': "hydrophone, pression, température, lumière, sondeur", 'Pièces imprimées': 'cales et supports'}[name]) for name, low, high in cost.groups()]
done = ["Le principe de plongée, expliqué par une animation.", "Une maquette 3D pièce par pièce, où chaque pièce dit d'où elle vient et ce qu'elle coûte.",
        "Les calculs : tenue de la coque à la pression, efforts, masse, stabilité.", "Le programme du flotteur : décisions, pilotage du tube, messages. Il tourne dans un flotteur simulé, visible sur cette page.",
        "Un bilan d'énergie tiré de cette simulation, poste par poste, et le choix des piles qui en découle.", "Le schéma électronique au niveau des modules, contrôlé dans KiCad.",
        "Le serveur de la flotte, et une flotte de mille flotteurs simulée avec lui sur les courants réels de la Méditerranée.", "Une liste de pièces du commerce, avec leurs prix relevés chez un fournisseur."]
todo = ["Aucune pièce n'a encore été achetée ni assemblée : tout ce qui précède est du calcul.", "L'étanchéité du tube qui coulisse est le premier essai à faire : c'est le pari technique du projet, et la seule pièce qu'on ne sait pas simuler.",
        "L'écoute n'a jamais été testée, et le préamplificateur de l'hydrophone reste à dessiner.", "Les messages ne sont ni signés ni chiffrés, et le serveur ne reçoit pas encore le son.",
        "Le programme n'a pas encore tourné sur une vraie carte.", "Les règles pour laisser dériver un objet en mer ne sont pas encore vérifiées."]
# ce que les simulations désignent comme prochaines mesures, dans l'ordre : (quoi, pourquoi, comment)
nexts = [("Le joint qui glisse", "S'il fuit, il n'y a pas de flotteur. Son frottement entre aussi dans la consommation du vérin.", "Un bouchon, la traversée, le raccord et 40 cm de tube de 32 : cent allers-retours sous 5 bars d'eau, effort mesuré."),
         ("Le vérin", "C'est le premier poste d'énergie avec l'écoute. Son courant réel et sa vitesse sont estimés.", "Vérin sur alimentation de laboratoire, commandé par impulsions, chargé de 25 à 50 kg."),
         ("La coque sous pression", "Sa tenue, et de combien elle rétrécit : ce chiffre décide de l'effort pour tenir une profondeur.", "Coque vide lestée, descendue au bout d'une corde par paliers, pesée dans l'eau à chaque palier."),
         ("La carte au repos et en écoute", "La veille et l'écoute font la moitié du bilan ; le régulateur seul consomme 1 mA.", "Mesure du courant de chaque carte, modem éteint, en veille, en écoute, en émission."),
         ("L'hydrophone et son préamplificateur", "La raison d'être du projet : entend-on assez bien, et le flotteur se parasite-t-il lui-même ?", "Enregistrements en bassine, cartes allumées une à une, puis vérin en marche."),
         ("Les piles sous des appels de courant", "Leur capacité est donnée pour un courant régulier ; le vérin tire par à-coups.", "Dix-huit piles en série, déchargées avec le profil de courant de la simulation.")]
limits = ["Le flotteur ne sait que monter et descendre. Il va où le courant le porte, et ne s'oriente qu'un peu.", "Il envoie ses données par le réseau mobile, donc près des côtes. Au large, il enregistre et attend de revenir.",
          "Un hydrophone dit qu'une espèce est passée, à quelle heure et où. Pour quelques espèces, comme le grand dauphin et son sifflement signature, on peut espérer reconnaître un même animal et donner un nombre minimal d'individus ; on ne compte pas une population.", "Certains flotteurs ne reviendront pas. On le dira, et on comptera les pertes.",
          "Les piles durent un à deux mois et demi selon la mission. Ensuite il faut le repêcher, changer les piles et le remettre à l'eau."]
dream = [("Une carte vivante des océans", "Chaque flotteur a sa page : qui l'a construit, où il a été mis à l'eau, son trajet, ce qu'il a entendu. Ensemble, une carte de qui vit où, et quand."),
         ("Parler depuis le large", "Un opérateur de satellites qui ouvre une liaison de données à ces flotteurs : pour lui, presque rien ; pour le projet, tout l'océan au lieu des côtes."),
         ("Une traversée", "Des flotteurs mis à l'eau d'un côté de l'Atlantique, portés par le Gulf Stream, repêchés de l'autre."),
         ("Des kits dans les écoles", "Un carton, une notice, une classe : chaque lycée du littoral construit, met à l'eau et suit son flotteur."),
         ("Mesurer la chimie de la mer", "Acidité, oxygène : des capteurs aujourd'hui trop chers ou trop fragiles, qu'une tête de sonde interchangeable permettrait d'essayer."),
         ("Des versions qui s'améliorent", "Les plans sont libres et changent avec les retours de ceux qui construisent. Personne n'est propriétaire du design.")]
questions = [
    ("Un hydrophone bon marché permet-il de tracer les sifflements des dauphins ?", "Probablement oui. Des équipes suivent déjà des dauphins par leur sifflement signature avec des enregistreurs posés en mer, et un hydrophone de recherche fait de pièces à quelques euros couvre jusqu'à 35 kHz, quand les sifflements sont entre 5 et 25 kHz. Les clics, plus aigus, ne seront captés qu'en partie.", "Avis d'un acousticien, puis essai en mer à côté d'un hydrophone de référence."),
    ("Le joint tient-il quand le tube coulisse ?", "On ne sait pas. Le raccord utilisé est prévu pour un tube immobile.", "Essai à l'eau sous 5 bars, cent allers et retours."),
    ("Le flotteur peut-il s'orienter en choisissant sa profondeur ?", "Un peu, et assez pour compter. Sur les courants réels de 2024 en Méditerranée nord-occidentale, la surface et 30 m diffèrent en moyenne de 7 cm/s, soit environ 6 km par jour de marge. En simulation, un flotteur guidé par un serveur qui connaît les courants rejoint un port environ une fois sur trois, contre une fois sur vingt-cinq s'il ne cherche pas à rentrer.", "Refaire le calcul avec des prévisions imparfaites et d'autres années, puis mesurer en mer."),
    ("Combien de temps tient-il sur ses piles ?", "D'après la simulation complète : un mois et demi à deux mois et demi s'il écoute dix minutes par heure à 15 m, trois à quatre semaines en continu. Le vérin, qui corrige sans cesse pour tenir la profondeur, pèse autant que l'écoute.", "Mesure de la consommation réelle de chaque carte et du vérin."),
    ("Jusqu'où capte-t-il le réseau, et à quel débit ?", "On ne sait pas. Le débit décide de ce qu'il peut envoyer : avec un modem lent, les empreintes et quelques extraits ; avec un modem rapide, tous les extraits.", "Essai depuis un bateau, à distances croissantes de la côte."),
    ("Quelle part des flotteurs revient ?", "On ne sait pas. C'est la question qui décide de l'économie du projet, puisque le son complet revient avec le flotteur.", "Simulation de flotte, puis premières mises à l'eau près des côtes."),
    ("Que devient-il après trois mois en mer ?", "Des organismes se fixent sur tout ce qui trempe, y compris le tube qui coulisse et l'hydrophone.", "Trempage de pièces dans un port."),
    ("Le flotteur s'entend-il lui-même ?", "Le vérin est coupé pendant l'écoute, mais le modem et les alimentations peuvent parasiter un signal très faible.", "Enregistrement en bassine, cartes allumées une à une."),
    ("A-t-on le droit de laisser dériver un flotteur ?", "Pas encore vérifié, et sans doute différent d'un pays à l'autre.", "Demande aux autorités maritimes, appui d'un laboratoire partenaire.")]
actors = [
    ("Lycées et écoles d'ingénieurs du littoral", "Ils assemblent, testent et éprouvent les flotteurs. Chaque défaut trouvé devient une correction proposée dans le dépôt du projet.", "Un vrai projet d'ingénierie, de la mécanique au traitement du signal, et leur flotteur sur la carte."),
    ("Piscines municipales et clubs de plongée", "Un bassin pour les premiers essais : étanchéité, équilibre, montée et descente. Des plongeurs pour observer et récupérer.", "Une animation scientifique, et leur nom sur les essais."),
    ("Écoles de voile, plaisanciers, pêcheurs", "Ils mettent à l'eau, et ils repêchent quand un flotteur demande à rentrer près de chez eux.", "Un rôle dans une campagne de mesure, et les données de leur coin de mer."),
    ("Laboratoires et navires de recherche", "Ils disent ce qui vaut la peine d'être mesuré, critiquent la méthode, et ramassent un flotteur quand leur route passe à côté.", "Des oreilles bon marché dans les zones qu'ils ne couvrent pas, et une archive ouverte de sons bruts."),
    ("Associations qui suivent les cétacés", "Leur connaissance des espèces, leurs catalogues de sons, leurs sorties en mer.", "Une écoute de jour comme de nuit, là où l'observation aux jumelles s'arrête."),
    ("Bateaux bénévoles, d'exploration et d'expédition", "Voiliers d'association, bateaux d'expédition, équipages qui partent loin : ils emportent des flotteurs, les mettent à l'eau sur leur route et en repêchent au passage.", "Une mission scientifique à bord, et la trace de leur route dans les données."),
    ("Fournisseurs de pièces", "Tubes, raccords, vérins, hydrophones : des lots pour les essais, dont une partie sera détruite.", "Leurs pièces citées dans les plans que tout le monde suivra."),
    ("Opérateurs de réseau mobile ou satellite", "Quelques liaisons de données ouvertes aux flotteurs.", "Une part visible dans un projet scientifique et éducatif ouvert."),
    ("Développeurs et bricoleurs", "Le logiciel embarqué, le serveur, la simulation, les pièces à imprimer.", "Un projet libre de bout en bout, où chaque contribution finit en mer.")]
phases = [
    ("Phase 0 · Sur le papier", "Où on en est. Plans, calculs, simulation du flotteur et de la flotte, jusqu'à une version qu'on estime prête à construire. Le flotteur, le serveur et la flotte sont simulés. Viennent ensuite des essais pièce par pièce, puis un prototype en piscine."),
    ("Phase 1 · Les côtes de France", "Méditerranée, Atlantique, Manche : trois mers très différentes pour éprouver le même flotteur, avec ou sans marée, en eau calme ou agitée. Des flotteurs près des côtes, reliés par le réseau mobile, mis à l'eau et repêchés par des lycées, des clubs et des navires de chaque région. Un financement participatif en France pour les premiers exemplaires."),
    ("Phase 2 · Le monde", "Avec une liaison par satellite, la côte n'est plus une limite pour les données : un flotteur peut donner des nouvelles du large. Des kits, d'autres pays, une campagne internationale. Il restera à résoudre ce que devient un flotteur que personne ne peut aller chercher.")]
people = [("Un ou une prof de sciences de l'ingénieur", "pour en faire un projet de première ou de terminale, dans un lycée du littoral."), ("Quelqu'un qui va en mer", "école de voile, club, plaisancier : pour mettre à l'eau, puis repêcher."),
          ("Quelqu'un qui connaît l'acoustique ou l'océanographie", "pour critiquer le projet avant qu'il n'avance : ce qui est utile à mesurer, et ce qui ne l'est pas."),
          ("Un fournisseur de pièces", "tubes et raccords PVC pression, vérin, hydrophone : quelques jeux de pièces, dont une partie sera détruite aux essais.")]

# (pictogramme, nom courant, à quoi ça sert, lignes de cost.items)
shopping = [("tube", "Tube PVC de 110", "la coque", [0]), ("cap", "Bouchon à coller", "ferme le bas", [1]), ("union", "Raccord union", "la seule ouverture, vissée à la main", [2]), ("sleeve", "3 manchons", "anneaux de renfort", [3]),
    ("reducer", "Réductions", "ferment le haut", [4]), ("tube", "Tubes de 25 et de 32", "le mât et le plongeur", [5, 9]), ("glue", "Colle PVC", "soude les pièces", [6]), ("tank", "Traversée de réservoir", "passe le fond", [7]),
    ("compression", "Raccord à compression", "le joint qui glisse", [8, 10]), ("resin", "Résine", "remplit le plongeur", [11]), ("actuator", "Vérin électrique", "pousse et tire le tube", [12]), ("cell", "20 piles D", "l'énergie, et du lest", [13]),
    ("lead", "Lest", "environ 1,5 kg", [14, 15]), ("board", "Carte principale", "ESP32-S3, modem mobile et GPS sur une seule carte ; alimentée en 5 V", [16]), ("board", "Régulateur 5 V", "abaisse la tension des piles pour la carte", [17]), ("board", "Commande du vérin", "pont en H, 6,5 à 45 V : branchée directement sur les piles", [18]),
    ("board", "Carte audio", "numérise le son, 24 bits ; 5 V et 3,3 V", [19]), ("sensor", "Antennes", "réseau mobile et GPS, dans le mât", [20]), ("board", "Mémoire, mesure, fils", "carte mémoire, mesure de tension et de courant, connecteurs", [21]),
    ("hydrophone", "Hydrophone", "l'oreille, faite main en France ; avec son préamplificateur", [23, 24]), ("sensor", "Capteur de pression", "donne la profondeur ; 3,3 V", [22]), ("sensor", "Autres capteurs", "température, lumière, baromètre, fuite ; 3,3 V", [25]),
    ("print", "Pièces imprimées", "cales et supports", [26])]
assert sorted(i for s in shopping for i in s[3]) == list(range(len(cost.items))), "chaque ligne de coût doit apparaître une fois dans la liste de courses"
def price(ids):
    rows = [cost.items[i] for i in ids]; low, high = sum(r[2] for r in rows), sum(r[3] for r in rows)
    return ("" if all(r[4] == "relevé" for r in rows) else "environ ") + cost.euros(low, high)

HERE = os.path.dirname(os.path.abspath(__file__))
for name, svg in [("loop", figures.loop()), ("exchange", figures.exchange()), ("power", figures.power())]:
    open(os.path.join(HERE, "img", name + ".svg"), "w", encoding="utf-8").write(svg)
    open(os.path.join(HERE, "img", name + ".en.svg"), "w", encoding="utf-8").write(figures.en(svg))

TITLE = "OpenSearen : un flotteur open source pour écouter la mer"
# Qui ne lit pas le français arrive sur la version anglaise, sauf s'il a choisi le français (lien du menu, retenu par le navigateur).
REDIRECT = """<script>try { var chosen = localStorage.getItem("lang"), french = /^fr/i.test(navigator.language || "fr"); if (/[?&]lang=fr/.test(location.search)) localStorage.setItem("lang", "fr"); else if (chosen === "en" || (!chosen && !french)) location.replace("en.html" + location.hash); } catch (e) {}</script>"""

html = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>{TITLE}</title><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="alternate" hreflang="fr" href="https://pierreclr.github.io/opensearen/"><link rel="alternate" hreflang="en" href="https://pierreclr.github.io/opensearen/en.html"><link rel="alternate" hreflang="x-default" href="https://pierreclr.github.io/opensearen/en.html">
{REDIRECT}
<style>
:root {{ --bg:#f4f6f8; --panel:#fff; --ink:#15202b; --soft:#5d6b78; --line:#dde3e9; --sea:#0f5e9c; --deep:#0b2f4f; --warm:#e8792a; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#0d151c; --panel:#15212b; --ink:#e8eef3; --soft:#93a3b1; --line:#263744; --sea:#5aa9e6; --deep:#081019; }} }}
* {{ box-sizing:border-box; }} html {{ scroll-behavior:smooth; }} body {{ margin:0; background:var(--bg); color:var(--ink); font:17px/1.6 -apple-system, system-ui, sans-serif; }}
header {{ background:linear-gradient(#1b7fc4, var(--deep)); color:#fff; padding:72px 24px 56px; }} header div, main, nav div {{ max-width:880px; margin:0 auto; }}
h1 {{ font-size:40px; line-height:1.15; margin:0 0 16px; letter-spacing:-.01em; }} header p {{ font-size:20px; margin:0; max-width:700px; opacity:.92; }}
.tag {{ display:inline-block; font-size:13px; letter-spacing:.08em; text-transform:uppercase; border:1px solid rgba(255,255,255,.5); border-radius:99px; padding:3px 12px; margin-bottom:22px; }}
nav {{ position:sticky; top:0; z-index:5; background:var(--deep); padding:10px 24px; }} nav a {{ color:#cfe3f5; text-decoration:none; font-size:14px; margin-right:18px; white-space:nowrap; }} nav div {{ overflow:auto; white-space:nowrap; max-width:none; width:auto; text-align:center; }} nav a:last-child {{ margin-right:0; }}
main {{ padding:8px 24px 80px; }} h2 {{ font-size:28px; margin:64px 0 12px; scroll-margin-top:56px; }} h3 {{ font-size:19px; margin:34px 0 10px; }} p {{ margin:0 0 14px; }} .soft {{ color:var(--soft); font-size:15px; }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:14px; }} .card {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:18px; }}
.card b {{ display:block; margin-bottom:4px; }} .big {{ display:block; font-size:30px; font-weight:800; color:var(--sea); line-height:1.2; }} .n {{ display:inline-block; width:28px; height:28px; line-height:28px; text-align:center; border-radius:50%; background:var(--sea); color:#fff; font-weight:700; font-size:14px; margin-bottom:8px; }}
.split {{ display:grid; grid-template-columns:minmax(0, 1fr) 300px; gap:24px; align-items:start; }} @media (max-width:760px) {{ .split {{ grid-template-columns:1fr; }} h1 {{ font-size:30px; }} }}
figure {{ margin:0; background:#fff; border:1px solid var(--line); border-radius:12px; padding:8px; }} figure svg {{ display:block; width:100%; height:auto; }} .shop {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(150px, 1fr)); gap:10px; }} .shop .card {{ padding:10px 12px 12px; display:flex; flex-direction:column; gap:2px; }} .shop svg {{ width:100%; height:auto; background:#f4f6f8; border-radius:8px; margin-bottom:6px; }} .shop span {{ font-size:13px; color:var(--soft); }} .shop i {{ font-style:normal; font-size:13px; font-weight:600; color:var(--sea); margin-top:auto; padding-top:4px; }}
figcaption {{ font-size:13px; color:#5d6b78; padding:4px 6px; }}
svg text {{ font:22px -apple-system, system-ui, sans-serif; fill:#222; }} .dim {{ stroke:#888; }} .axis {{ stroke:none; }}
.wide {{ width:min(1120px, 100vw - 32px); margin:14px 0 6px 50%; transform:translateX(-50%); }} iframe, canvas {{ display:block; width:100%; border:1px solid var(--line); border-radius:12px; background:#fff; }} canvas {{ height:auto; border:0; }}
ul {{ padding-left:20px; margin:0; }} li {{ margin:6px 0; }} table {{ border-collapse:collapse; width:100%; }} td, th {{ padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:top; text-align:left; }} th {{ font-size:13px; color:var(--soft); }} .cost td:nth-child(2) {{ white-space:nowrap; font-weight:600; }} .cost td:nth-child(3) {{ color:var(--soft); font-size:14px; }}
.yes li::marker {{ color:#2a9d5c; }} .no li::marker {{ color:var(--warm); }} .call {{ background:var(--deep); color:#fff; border-radius:14px; padding:28px; margin-top:64px; }} .call h2 {{ margin-top:0; }} .call .card {{ color:var(--ink); }} a {{ color:var(--sea); }}
blockquote {{ margin:18px 0; padding:16px 20px; border-left:4px solid var(--sea); background:var(--panel); border-radius:0 12px 12px 0; font-size:20px; }}
</style></head><body>
<header><div><span class="tag">OpenSearen · projet open source · licence MIT · en cours de conception</span>
<h1>Un flotteur à construire soi-même, pour écouter et mesurer la mer</h1>
<p>Un tube de plomberie, un vérin, des piles du commerce et un hydrophone. On le met à l'eau, il plonge, il écoute et il mesure, il remonte dire où il est. Les plans sont libres : un lycée, un club de voile ou un curieux peut construire le sien, et rejoindre la flotte. Personne n'y arrivera seul : le projet existe si ceux qui enseignent, naviguent et étudient la mer s'y mettent ensemble.</p></div></header>
<nav><div><a href="#but">Le but</a><a href="#flotteur">Le flotteur</a><a href="#flotte">La flotte</a><a href="#ensemble">À plusieurs</a><a href="#etat">Où on en est</a><a href="#questions">Questions ouvertes</a><a href="#cout">Le coût</a><a href="#chemin">Le chemin</a><a href="#reve">Le rêve</a><a href="#appel">Participer</a><a href="en.html" lang="en" onclick="try{{localStorage.setItem('lang','en')}}catch(e){{}}">English</a><a href="https://github.com/pierreclr/opensearen">GitHub</a></div></nav>
<main>
<h2 id="but">Le but</h2>
<blockquote>Écouter et mesurer la mer, en commençant par les côtes, là où les instruments des scientifiques vont peu, avec des flotteurs assez simples pour être construits et relancés par n'importe qui. Et en faire une archive ouverte de sons bruts, que la recherche pourra réanalyser à mesure que ses méthodes progressent.</blockquote>
<p>Les océanographes ont des milliers de flotteurs au large, faits pour plonger à 2 000 mètres : ils ne peuvent pas travailler dans les petits fonds près des côtes. Il existe déjà quelques flotteurs à bas coût, presque tous pour la température et le sel, construits à l'unité dans des laboratoires. Nous n'en avons trouvé aucun qui écoute, ni aucun pensé pour être construit en nombre et suivi en réseau. C'est cette place que le projet veut prendre.</p>
<h3>Ce que chaque plongée rapporte</h3>
<div class="card"><table><tr><th>Mesure</th><th>Comment</th><th>À quoi ça sert</th><th>Quand</th></tr>{rows(measures)}</table></div>

<h2 id="flotteur">Le flotteur</h2>
<div class="split"><div class="grid" style="grid-template-columns:1fr">{"".join(f'<div class="card"><span class="n">{i + 1}</span><b>{a}</b>{b}</div>' for i, (a, b) in enumerate(steps))}</div>
<figure><svg viewBox="60 30 640 {plans.height + 20:.0f}">{"".join(plans.cut)}</svg><figcaption>Coupe à l'échelle de la version 4 : {fr((plans.T + 424) / 1000, 2)} m de haut, {fr(total)} kg, {budget.CELLS} piles D, coque de 110 mm.</figcaption></figure></div>
<h3>La liste de courses</h3>
<p class="soft">Rien d'exotique : de la plomberie de piscine, des piles de supermarché, des cartes électroniques de loisir. On coupe, on colle, on visse, on branche. C'est ce qui en fait un projet de lycée ou de club.</p>
<div class="shop">{"".join(f'<div class="card">{figures.picto(k)}<b>{a}</b><span>{b}</span><i>{price(ids)}</i></div>' for k, a, b, ids in shopping)}</div>
<p class="soft">Dessins, pas photos : les pièces n'ont pas encore été achetées. Les prix « environ » sont des estimations.</p>
<h3>Qui alimente quoi</h3>
<p class="soft">Trois tensions à bord : celle des piles pour le vérin, du 5 V pour les cartes, du 3,3 V pour les capteurs. Les limites de chaque composant ont été lues sur les fiches des fabricants ; rien n'a encore été branché.</p>
<figure><img src="img/power.svg" alt="Schéma d'alimentation : les piles alimentent la commande du vérin directement, et un régulateur 5 V pour la carte principale et la carte audio ; la carte principale fournit le 3,3 V des capteurs." style="display:block;width:100%;height:auto"></figure>
<h3>Le schéma électronique</h3>
<p class="soft">Chaque module, ses broches, et le nom du fil qui les relie : deux broches qui portent le même nom sont reliées. Le fichier s'ouvre dans KiCad, un logiciel libre, et se trouve dans <a href="https://github.com/pierreclr/opensearen/tree/main/hardware/electronics">hardware/electronics</a>. <a href="img/schematic.svg">Voir en grand.</a></p>
<figure><a href="img/schematic.svg"><img src="img/schematic.svg" alt="Schéma électronique du flotteur au niveau des modules : piles, mesure, commande du vérin, régulateur, carte principale, carte audio, capteurs, antennes." style="display:block;width:100%;height:auto"></a></figure>
<h3>Le principe, en mouvement</h3>
<p class="soft">Le flotteur ne change jamais de poids : il change de volume. La démonstration tourne seule ; décoche-la pour piloter le tube à la main.</p>
<div class="wide"><iframe src="principle.html" height="820" title="Animation du principe" loading="lazy"></iframe></div>
<h3>Le flotteur simulé</h3>
<p class="soft">Le programme destiné à la carte tourne ici pour de bon, dans un monde simulé : la poussée de l'eau, le vérin, le capteur de pression, les piles, le GPS, le modem, le serveur. Change sa mission, coupe le réseau, provoque une fuite. Les constantes physiques sont des estimations : rien n'a encore été mesuré. <a href="twin.html">L'ouvrir en grand.</a></p>
<div class="wide"><iframe src="twin.html" height="960" title="Le flotteur simulé" loading="lazy" data-fixed></iframe></div>
<h3>La maquette, pièce par pièce</h3>
<p class="soft">Fais tourner le flotteur, coupe la coque, sors le bloc intérieur. Chaque pièce dit ce qu'elle fait, de quoi elle est faite, où elle s'achète et ce qui reste à vérifier.</p>
<div class="wide"><iframe src="model.html" height="760" data-fixed title="Maquette 3D" loading="lazy"></iframe></div>
<p class="soft">Les cotes, la liste de coupe et tous les calculs sont dans <a href="plans.html">le dossier de plans</a>.</p>

<h2 id="flotte">La flotte</h2>
<p>Un flotteur seul raconte une petite histoire. Ce qui a de la valeur, c'est la flotte : des dizaines puis des centaines de flotteurs identiques, mis à l'eau par des gens différents, qui partagent leurs données, et que le réseau aide à répartir, à suivre et à repêcher.</p>
<div class="wide"><canvas id="fleet" width="1760" height="880"></canvas></div>
<p class="soft">Schéma de principe : les courants, les vitesses et les chiffres de cette animation sont inventés. Les points blancs mesurent, les orange rentrent parce que leurs piles baissent, les rouges attendent un bateau, les gris sont perdus. Un cercle vert marque un envoi de données.</p>
<h3>La boucle de la flotte</h3>
<p class="soft">Chaque flotteur qui remonte dit où l'eau l'a emmené. Le serveur s'en sert pour corriger sa carte des courants, puis choisit la prochaine profondeur de chacun.</p>
<figure><img src="img/loop.svg" alt="La boucle de la flotte : les flotteurs envoient positions, sons et mesures au serveur ; le serveur corrige la carte des courants et renvoie une mission à chacun." style="display:block;width:100%;height:auto"></figure>
<h3>Ce qui s'échange à chaque remontée</h3>
<p class="soft">Le réseau coûte de l'énergie et de l'abonnement : les messages sont minuscules, sauf le son brut, qu'on choisit.</p>
<figure><img src="img/exchange.svg" alt="Ce qui s'échange à chaque remontée : état, détections et extraits sonores montent ; accusé de réception et prochaine mission descendent." style="display:block;width:100%;height:auto"></figure>
<h3>Ce que dit la simulation de flotte</h3>
<p class="soft">Mille flotteurs mis à l'eau depuis sept ports au fil de 2024, sur les courants réels du nord-ouest de la Méditerranée, pilotés par le serveur du projet. À mi-piles, il les ramène vers un port ; un bateau sort jusqu'à 30 km.</p>
<div class="grid"><div class="card"><span class="big">50 %</span><b>Un flotteur sur deux revient</b>sans aucune carte des courants : sa propre dérive, mesurée à chaque remontée, suffit à le guider.</div>
<div class="card"><span class="big">18 %</span><b>Près d'un sur cinq s'échoue</b>et 16 % sortent de la zone étudiée. Avec des courants parfaitement connus, les échouages tomberaient à 8 %.</div>
<div class="card"><span class="big">3 sur 4</span><b>Le réseau répond</b>à trois remontées sur quatre, pour une centaine d'octets par jour et par flotteur, hors son.</div>
<div class="card"><span class="big">non</span><b>Partager les dérives entre voisins n'aide pas</b>: près des côtes, le courant change trop vite d'un endroit à l'autre. Nous pensions le contraire.</div></div>
<p class="soft">Une seule année, une seule zone, une maille de 4 km qui voit mal le rivage, et un bateau supposé sortir à chaque fois : ce sont des ordres de grandeur. Le détail est dans le dépôt.</p>
<div class="grid" style="margin-top:14px">{cards(fleet)}</div>
<h3>Qui fait quoi</h3>
<div class="grid"><div class="card"><b>La machine</b><ul>{li(machine)}</ul></div><div class="card"><b>Le réseau</b><ul>{li(network)}</ul></div><div class="card"><b>Les contributeurs</b><ul>{li(humans)}</ul></div></div>

<h2 id="ensemble">Un projet qu'on ne fait pas seul</h2>
<p>Un flotteur se construit dans un garage. Une flotte, non. Il faut des gens pour assembler, d'autres pour tester, pour mettre à l'eau, pour repêcher, pour dire ce qui mérite d'être mesuré, pour ouvrir un bassin ou une liaison de données. Le projet n'aboutit que si ces acteurs s'en emparent ensemble, et chacun doit y trouver son compte.</p>
<div class="card"><table><tr><th>Qui</th><th>Ce qu'ils apportent</th><th>Ce qu'ils y gagnent</th></tr>{rows(actors)}</table></div>
<p class="soft" style="margin-top:14px">Aucun de ces acteurs n'a encore été sollicité : cette page sert à préparer la discussion. Les plans, le code et les résultats d'essais seront dans un dépôt ouvert, où chaque équipe pourra proposer ses changements et voir ceux des autres.</p>

<h2 id="etat">Où on en est, honnêtement</h2>
<div class="grid"><div class="card"><b>Ce qui est fait</b><ul class="yes">{li(done)}</ul></div><div class="card"><b>Ce qui ne l'est pas</b><ul class="no">{li(todo)}</ul></div></div>
<h3>Ce que les simulations disent de mesurer d'abord</h3>
<p class="soft">Le logiciel est simulé de bout en bout ; six grandeurs physiques restent estimées et portent presque toute l'incertitude. Dans l'ordre où il faut les lever :</p>
<div class="card"><table><tr><th>Quoi</th><th>Pourquoi</th><th>Comment</th></tr>{rows(nexts)}</table></div>
<p class="soft" style="margin-top:14px">Le projet avance d'abord en simulation, jusqu'à une version qu'on estime prête à être construite. Viennent ensuite un prototype en piscine, puis en lac, puis en mer. Aucune date n'est fixée.</p>
<h3>Ce qu'un flotteur ne fait pas</h3>
<div class="card"><ul>{li(limits)}</ul></div>

<h2 id="questions">Les questions ouvertes</h2>
<p>Le projet est à l'état d'embryon. Avant de construire, on cherche à lever un maximum de questions. Si vous connaissez la réponse à l'une d'elles, c'est exactement l'aide dont on a besoin.</p>
<div class="card"><table><tr><th>La question</th><th>Ce qu'on sait aujourd'hui</th><th>Comment on le saura</th></tr>{rows(questions)}</table></div>

<h2 id="cout">Ce que coûte un flotteur</h2>
<div class="card"><table class="cost">{rows(costs)}</table>
<p style="margin:12px 0 0"><b>Total des pièces d'un prototype : {cost.euros(*cost.total())}.</b></p>
<p class="soft" style="margin:6px 0 0">{cost.euros(*cost.total("relevé"))} viennent de prix relevés chez des vendeurs ; le reste ({cost.euros(*cost.total("estimé"))}) est estimé, faute de pièces choisies. L'hydrophone est un modèle fait main en France, à 80 € ; sa tenue en profondeur reste à vérifier. Hors port, hors outillage, hors abonnement de données. Le remplacement des 18 piles coûte 22 à 30 €.</p></div>

<h2 id="chemin">Le chemin</h2>
<p>La côte est le point de départ, pas la limite. Ce qui borne le projet au début, c'est la liaison : tant qu'un flotteur parle par le réseau mobile, il doit rester à portée de terre.</p>
<div class="grid">{cards(phases)}</div>
<p class="soft" style="margin-top:14px">Aucune date n'est attachée à ces phases. Chacune commence quand la précédente a fait ses preuves.</p>

<h2 id="reve">Le rêve</h2>
<p>Rien de ce qui suit n'est promis. C'est ce qui serait formidable, si des gens et des entreprises s'emparent du projet.</p>
<div class="grid">{cards(dream)}</div>

<div class="call" id="appel"><h2>On cherche deux ou trois personnes pour commencer</h2>
<p>Le projet démarre vraiment s'il n'est pas porté par une seule personne. Voici qui manque :</p>
<div class="grid">{cards(people)}</div>
<p style="margin:18px 0 0">Tout est ouvert, sous licence MIT : plans, calculs, code, et les erreurs aussi. {CONTACT}</p></div>
</main><script src="fleet.js"></script>
<script>
// Chaque aperçu prend la hauteur de son contenu : pas de barre de défilement dans la page.
for (const frame of document.querySelectorAll("iframe:not([data-fixed])")) {{
  frame.setAttribute("scrolling", "no");
  const fit = () => {{ try {{ const d = frame.contentDocument; if (d && d.body) frame.style.height = Math.ceil(d.documentElement.getBoundingClientRect().height) + 2 + "px"; }} catch (e) {{}} }};
  const watch = () => {{ fit(); try {{ new ResizeObserver(fit).observe(frame.contentDocument.documentElement); }} catch (e) {{}} }};
  frame.addEventListener("load", watch); if (frame.contentDocument && frame.contentDocument.readyState === "complete") watch();
}}
</script></body></html>"""
# La version anglaise : même en-tête, même style, mêmes scripts ; seul le corps change (docs/en.py).
i, j = html.index("<header>"), html.index("</main>")
head = html[:i].replace('<html lang="fr">', '<html lang="en">').replace(TITLE, en.TITLE).replace(REDIRECT, "")
assert 'lang="en"' in head and en.TITLE in head and "location.replace" not in head
if __name__ == "__main__":
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(html)
    open(os.path.join(HERE, "en.html"), "w", encoding="utf-8").write(head + en.body(sys.modules[__name__]) + html[j:])
    print("docs/index.html et docs/en.html écrits")
