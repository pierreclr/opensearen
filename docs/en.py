"""Version anglaise du site : le texte et le corps de la page. Importé par build.py, qui fournit l'en-tête, le style et les scripts.

Le français (build.py) fait référence : toute modification du texte se fait là d'abord, puis ici.
Les listes suivent le même ordre que celles de build.py.
"""
import re

TITLE = "OpenSearen: an open source float to listen to the sea"
CONTACT = 'To take part or ask a question: <a href="https://github.com/pierreclr/opensearen/issues" style="color:#cfe3f5">open an issue on the repository</a>.'

measures = [("Sound", "off-the-shelf hydrophone", "presence of cetaceans, boat noise", "first version"),
            ("Temperature", "a few euros, accurate to 0.1 °C", "marine heatwaves, water layers", "first version"),
            ("Depth of the seabed", "sounder made of a piezo disc and the hydrophone", "charts of shallow waters", "first version, range to be measured"),
            ("Light", "a few euros", "water clarity", "first version"),
            ("Salinity", "doable at low cost, to about 1 %", "river plumes, water masses", "optional"),
            ("Acidity, oxygen", "sensors that are expensive or drift", "chemical health of the sea", "the dream")]
steps = [("It dives without propulsion.", "An actuator pushes a tube out under the hull, or pulls it back in. Tube out, the float takes up more room and rises. Tube in, it sinks. Once at its depth, it uses no power at all."),
         ("It measures and it listens.", "All the sensors sit at the end of that tube, in the water. On each dive: a temperature and light profile, the distance to the seabed, and what the hydrophone heard."),
         ("It comes up and reports.", "At the surface its mast clears the water: a GPS fix, then upload over the mobile network. Too far from the coast, it keeps everything in memory and waits."),
         ("It drifts, then someone picks it up.", "It goes where the current takes it. When its batteries run low, it tries to come back towards a coast, where someone from the network fetches it, swaps the batteries and puts it back in the water.")]
machine = ["dives and surfaces on a schedule, between the surface and 30 m", "brings back a dated, located profile from every dive", "spots sounds, traces their fingerprint, keeps the full audio", "sends what it can at the surface; the rest comes back with it",
           "watches its own health: batteries, leaks, actuator effort", "at end of life, tries to get picked up"]
network = ["gathers the data of all floats into one open map", "knows where each float is, or was, and predicts where it is going", "advises where and when to launch to cover empty areas",
           "alerts people nearby when a float needs picking up", "gives each float its orders when it has network"]
humans = ["build a float, alone or as a class", "launch it, or fund someone else's", "pick one up, refurbish it, relaunch it",
          "improve the plans, the code, the sensors", "use the data: students, researchers, the curious"]
fleet = [("Spread out", "A single float draws one line on the map. Launched from different ports on different dates, they cover a whole coast, in every season."),
         ("Steer without a motor", "A float has no propulsion, but it chooses its depth, and currents are not the same at the surface and at 30 m. So it can steer a little. The network tells it which way."),
         ("Come home to be picked up", "When its batteries run low, the float stops measuring and tries to return: it rides the currents that lead to the coast, then stays at the surface and gives its position."),
         ("Start again", "We take it out, clean it, change the batteries and seals, and relaunch it. The same floats serve several times; we count and publish the ones that do not come back.")]
GROUPS = {"Coque": ("Hull", "110 mm pipe, end cap, union, reducers, mast, three rings, cement"), "Plongeur": ("Plunger", "tank connector, compression fitting, 32 mm pipe, seals, resin, actuator"),
          "Énergie": ("Power", "20 D cells, ballast, contacts and hardware"), "Électronique": ("Electronics", "board with modem and GPS, regulator, actuator driver, audio, antennas, storage"),
          "Capteurs": ("Sensors", "hydrophone, pressure, temperature, light, sounder"), "Pièces imprimées": ("Printed parts", "spacers and brackets")}
done = ["The diving principle, explained by an animation.", "A 3D model, part by part, where each part says where it comes from and what it costs.",
        "The calculations: hull resistance to pressure, forces, mass, stability.", "The float's program: decisions, tube control, messages. It runs in a simulated float, visible on this page.",
        "An energy budget drawn from that simulation, item by item, and the battery choice that follows.", "The electronics schematic at module level, checked in KiCad.",
        "The fleet server, and a fleet of a thousand floats simulated with it on the real currents of the Mediterranean.", "A list of off-the-shelf parts, with prices read from a supplier."]
todo = ["No part has been bought or assembled yet: everything above is calculation.", "Sealing the sliding tube is the first test to run: it is the project's technical bet, and the one part we cannot simulate.",
        "Listening has never been tested, and the hydrophone preamplifier is still to be designed.", "Messages are neither signed nor encrypted, and the server does not receive sound yet.",
        "The program has not run on a real board yet.", "The rules for letting an object drift at sea have not been checked yet."]
nexts = [("The sliding seal", "If it leaks, there is no float. Its friction also counts in the actuator's consumption.", "An end cap, the tank connector, the fitting and 40 cm of 32 mm pipe: a hundred strokes under 5 bar of water, force measured."),
         ("The actuator", "With listening, it is the largest energy item. Its real current and speed are estimates.", "Actuator on a bench power supply, driven by pulses, loaded with 25 to 50 kg."),
         ("The hull under pressure", "Its strength, and how much it shrinks: that figure sets the effort needed to hold a depth.", "Empty ballasted hull, lowered on a rope in stages, weighed in water at each stage."),
         ("The board asleep and listening", "Sleep and listening make up half the budget; the regulator alone draws 1 mA.", "Current measured on each board, modem off, asleep, listening, transmitting."),
         ("The hydrophone and its preamplifier", "The reason the project exists: do we hear well enough, and does the float disturb itself?", "Recordings in a tub, boards switched on one by one, then actuator running."),
         ("Batteries under current peaks", "Their capacity is rated for a steady current; the actuator draws in bursts.", "Eighteen cells in series, discharged with the current profile from the simulation.")]
limits = ["The float can only go up and down. It goes where the current carries it, and steers only a little.", "It sends its data over the mobile network, so near the coast. Offshore, it records and waits to come back.",
          "A hydrophone tells that a species passed, at what time and where. For a few species, such as the bottlenose dolphin and its signature whistle, we can hope to recognise the same animal and give a minimum number of individuals; we do not count a population.", "Some floats will not come back. We will say so, and count the losses.",
          "Batteries last one to two and a half months depending on the mission. Then it must be picked up, given new batteries and relaunched."]
dream = [("A living map of the oceans", "Each float has its page: who built it, where it was launched, its track, what it heard. Together, a map of who lives where, and when."),
         ("Talking from the open sea", "A satellite operator opening a data link to these floats: for them, almost nothing; for the project, the whole ocean instead of the coasts."),
         ("A crossing", "Floats launched on one side of the Atlantic, carried by the Gulf Stream, picked up on the other."),
         ("Kits in schools", "A box, a manual, a class: every coastal high school builds, launches and follows its float."),
         ("Measuring the chemistry of the sea", "Acidity, oxygen: sensors that are too expensive or too fragile today, which a swappable probe head would let us try."),
         ("Versions that improve", "The plans are free and change with feedback from those who build. Nobody owns the design.")]
questions = [
    ("Can a cheap hydrophone trace dolphin whistles?", "Probably yes. Teams already follow dolphins by their signature whistle with recorders moored at sea, and a research hydrophone made from parts costing a few euros covers up to 35 kHz, while whistles lie between 5 and 25 kHz. Clicks, higher pitched, will only be partly captured.", "An acoustician's opinion, then a sea trial next to a reference hydrophone."),
    ("Does the seal hold when the tube slides?", "We do not know. The fitting we use is designed for a pipe that does not move.", "Water test under 5 bar, a hundred strokes."),
    ("Can the float steer by choosing its depth?", "A little, and enough to matter. On the real 2024 currents of the north-western Mediterranean, the surface and 30 m differ by 7 cm/s on average, about 6 km of leeway per day. In simulation, a float guided by a server that knows the currents reaches a port about one time in three, against one in twenty-five if it does not try to return.", "Redo the calculation with imperfect forecasts and other years, then measure at sea."),
    ("How long does it last on its batteries?", "According to the full simulation: one and a half to two and a half months if it listens ten minutes per hour at 15 m, three to four weeks listening continuously. The actuator, which keeps correcting to hold depth, weighs as much as listening.", "Measure the real consumption of each board and of the actuator."),
    ("How far out does it get network, and at what rate?", "We do not know. The rate decides what it can send: with a slow modem, fingerprints and a few clips; with a fast modem, every clip.", "Trial from a boat, at increasing distances from the coast."),
    ("What share of floats comes back?", "We do not know. It is the question that decides the project's economics, since the full audio comes back with the float.", "Fleet simulation, then first launches near the coast."),
    ("What happens to it after three months at sea?", "Organisms settle on everything that stays wet, including the sliding tube and the hydrophone.", "Soaking parts in a harbour."),
    ("Does the float hear itself?", "The actuator is off while listening, but the modem and power supplies can disturb a very faint signal.", "Recording in a tub, boards switched on one by one."),
    ("Are we allowed to let a float drift?", "Not checked yet, and probably different from one country to the next.", "Ask the maritime authorities, with the support of a partner laboratory.")]
actors = [
    ("Coastal high schools and engineering schools", "They assemble, test and stress the floats. Every flaw found becomes a fix proposed in the project repository.", "A real engineering project, from mechanics to signal processing, and their float on the map."),
    ("Public pools and diving clubs", "A pool for the first trials: sealing, trim, going up and down. Divers to watch and retrieve.", "A science activity, and their name on the trials."),
    ("Sailing schools, boaters, fishers", "They launch, and they pick up when a float asks to come home near them.", "A role in a measurement campaign, and the data from their patch of sea."),
    ("Laboratories and research vessels", "They say what is worth measuring, criticise the method, and collect a float when their route passes nearby.", "Cheap ears in areas they do not cover, and an open archive of raw sound."),
    ("Groups that monitor cetaceans", "Their knowledge of species, their sound catalogues, their trips at sea.", "Listening day and night, where watching through binoculars stops."),
    ("Volunteer, exploration and expedition boats", "Association sailboats, expedition vessels, crews going far: they carry floats, launch them along their route and pick some up on the way.", "A science mission on board, and the trace of their route in the data."),
    ("Parts suppliers", "Pipes, fittings, actuators, hydrophones: batches for testing, some of which will be destroyed.", "Their parts named in the plans everyone will follow."),
    ("Mobile or satellite network operators", "A few data links opened to the floats.", "A visible part in an open scientific and educational project."),
    ("Developers and makers", "The embedded software, the server, the simulation, the parts to print.", "A project that is open end to end, where every contribution ends up at sea.")]
phases = [
    ("Phase 0 · On paper", "Where we are. Plans, calculations, simulation of the float and the fleet, up to a version we believe is ready to build. The float, the server and the fleet are simulated. Next come part-by-part tests, then a prototype in a pool."),
    ("Phase 1 · The coasts of France", "Mediterranean, Atlantic, Channel: three very different seas to test the same float, with or without tides, in calm or rough water. Floats near the coast, linked by the mobile network, launched and picked up by schools, clubs and vessels of each region. Crowdfunding in France for the first units."),
    ("Phase 2 · The world", "With a satellite link, the coast is no longer a limit for data: a float can report from the open sea. Kits, other countries, an international campaign. We will still have to solve what becomes of a float nobody can go and fetch.")]
people = [("An engineering or science teacher", "to turn it into a class project, in a coastal high school."), ("Someone who goes to sea", "sailing school, club, boater: to launch, then pick up."),
          ("Someone who knows acoustics or oceanography", "to criticise the project before it moves on: what is useful to measure, and what is not."),
          ("A parts supplier", "pressure PVC pipes and fittings, actuator, hydrophone: a few sets of parts, some of which will be destroyed in testing.")]
# même ordre que `shopping` dans build.py : (nom courant, à quoi ça sert)
shopping = [("110 mm PVC pipe", "the hull"), ("Glue-on end cap", "closes the bottom"), ("Union fitting", "the only opening, screwed by hand"), ("3 couplers", "reinforcing rings"),
            ("Reducers", "close the top"), ("25 and 32 mm pipes", "the mast and the plunger"), ("PVC cement", "welds the parts"), ("Tank connector", "goes through the bottom"),
            ("Compression fitting", "the seal that slides"), ("Resin", "fills the plunger"), ("Electric actuator", "pushes and pulls the tube"), ("20 D cells", "the energy, and some ballast"),
            ("Ballast", "about 1.5 kg"), ("Main board", "ESP32-S3, mobile modem and GPS on one board; powered at 5 V"), ("5 V regulator", "steps the battery voltage down for the board"), ("Actuator driver", "H-bridge, 6.5 to 45 V: wired straight to the batteries"),
            ("Audio board", "digitises sound, 24 bits; 5 V and 3.3 V"), ("Antennas", "mobile network and GPS, in the mast"), ("Storage, metering, wires", "memory card, voltage and current measurement, connectors"),
            ("Hydrophone", "the ear, handmade in France; with its preamplifier"), ("Pressure sensor", "gives the depth; 3.3 V"), ("Other sensors", "temperature, light, barometer, leak; 3.3 V"),
            ("Printed parts", "spacers and brackets")]

def euros(low, high):
    return f"€{low:.0f}" if round(low) == round(high) else f"€{low:.0f} to €{high:.0f}"

# étiquettes de la coupe (hardware/plans.py), dans l'ordre où on les remplace
CUT = [("sommet du mât :", "top of the mast:"), ("pied du mât :", "foot of the mast:"), ("haut du tube de coque :", "top of the hull pipe:"), ("cartes :", "boards:"), ("plaque d'accroche du vérin :", "actuator mounting plate:"),
       ("vérin :", "actuator:"), ("piles :", "batteries:"), (", six étages", ", six tiers"), ("haut du raccord à compression :", "top of the compression fitting:"), ("bas du tube de coque :", "bottom of the hull pipe:"),
       ("bout du plongeur à l'équilibre :", "plunger tip at equilibrium:"), ("plongeur sorti à fond :", "plunger fully out:"), ("hydrophone 54 mm plus bas", "hydrophone 54 mm lower")]

def cut(svg):
    for a, b in CUT:
        assert a in svg, f"étiquette de la coupe introuvable : {a}"
        svg = svg.replace(a, b)
    svg = re.sub(r"(\d) à (\d)", r"\1 to \2", svg)
    assert not re.search(r"<text[^>]*>[^<]*[àéè]", svg), "une étiquette de la coupe n'est pas traduite"
    return svg

def body(b):
    """Le corps de la page, de <header> à la fin de <main>. `b` est le module build : ses fonctions de mise en forme et ses chiffres."""
    cost, plans, budget, figures, rows, cards, li = b.cost, b.plans, b.budget, b.figures, b.rows, b.cards, b.li
    assert len(shopping) == len(b.shopping) and all(len(x) == len(y) for x, y in [(measures, b.measures), (steps, b.steps), (machine, b.machine), (network, b.network), (humans, b.humans), (fleet, b.fleet), (done, b.done), (todo, b.todo), (nexts, b.nexts),
        (limits, b.limits), (dream, b.dream), (questions, b.questions), (actors, b.actors), (phases, b.phases), (people, b.people)]), "la version anglaise n'a pas le même nombre d'éléments que la française"
    def price(ids):
        items = [cost.items[i] for i in ids]
        return ("" if all(r[4] == "relevé" for r in items) else "about ") + euros(sum(r[2] for r in items), sum(r[3] for r in items))
    costs = [(GROUPS[name][0], euros(low, high), GROUPS[name][1]) for name, low, high in cost.groups()]
    cells = [i for i in cost.items if i[1].startswith("20 piles")][0]
    return f"""<header><div><span class="tag">OpenSearen · open source project · MIT licence · being designed</span>
<h1>A float you build yourself, to listen to and measure the sea</h1>
<p>A length of plumbing pipe, an actuator, shop-bought batteries and a hydrophone. You put it in the water, it dives, it listens and measures, it comes back up to say where it is. The plans are free: a high school, a sailing club or a curious person can build their own and join the fleet. Nobody will manage alone: the project exists if those who teach, sail and study the sea take it on together.</p></div></header>
<nav><div><a href="#but">The goal</a><a href="#flotteur">The float</a><a href="#flotte">The fleet</a><a href="#ensemble">Together</a><a href="#etat">Where we are</a><a href="#questions">Open questions</a><a href="#cout">The cost</a><a href="#chemin">The path</a><a href="#reve">The dream</a><a href="#appel">Take part</a><a href="index.html?lang=fr" lang="fr" onclick="try{{localStorage.setItem('lang','fr')}}catch(e){{}}">Français</a><a href="https://github.com/pierreclr/opensearen">GitHub</a></div></nav>
<main>
<h2 id="but">The goal</h2>
<blockquote>To listen to and measure the sea, starting with the coasts, where scientists' instruments rarely go, with floats simple enough to be built and relaunched by anyone. And to make it an open archive of raw sound, which research can re-analyse as its methods improve.</blockquote>
<p>Oceanographers have thousands of floats offshore, made to dive to 2,000 metres: they cannot work in shallow water near the coast. A few low-cost floats already exist, almost all for temperature and salt, built one at a time in laboratories. We found none that listens, and none designed to be built in numbers and followed as a network. That is the place this project wants to take.</p>
<h3>What each dive brings back</h3>
<div class="card"><table><tr><th>Measurement</th><th>How</th><th>What it is for</th><th>When</th></tr>{rows(measures)}</table></div>

<h2 id="flotteur">The float</h2>
<div class="split"><div class="grid" style="grid-template-columns:1fr">{"".join(f'<div class="card"><span class="n">{i + 1}</span><b>{a}</b>{t}</div>' for i, (a, t) in enumerate(steps))}</div>
<figure><svg viewBox="60 30 640 {plans.height + 20:.0f}">{cut("".join(plans.cut))}</svg><figcaption>Section to scale of version 4: {(plans.T + 424) / 1000:.2f} m tall, {b.total:.1f} kg, {budget.CELLS} D cells, 110 mm hull. Levels in millimetres.</figcaption></figure></div>
<h3>The shopping list</h3>
<p class="soft">Nothing exotic: swimming-pool plumbing, supermarket batteries, hobby electronics boards. You cut, glue, screw and plug. That is what makes it a project for a school or a club.</p>
<div class="shop">{"".join(f'<div class="card">{figures.picto(k)}<b>{name}</b><span>{use}</span><i>{price(ids)}</i></div>' for (k, _, _, ids), (name, use) in zip(b.shopping, shopping))}</div>
<p class="soft">Drawings, not photos: the parts have not been bought yet. Prices marked "about" are estimates. Prices were read from French suppliers.</p>
<h3>What powers what</h3>
<p class="soft">Three voltages on board: the batteries' for the actuator, 5 V for the boards, 3.3 V for the sensors. Each component's limits were read from the manufacturers' datasheets; nothing has been wired yet.</p>
<figure><img src="img/power.en.svg" alt="Power diagram: the batteries feed the actuator driver directly, and a 5 V regulator for the main board and the audio board; the main board supplies 3.3 V to the sensors." style="display:block;width:100%;height:auto"></figure>
<h3>The electronics schematic</h3>
<p class="soft">Each module, its pins, and the name of the wire that links them: two pins carrying the same name are connected. The file opens in KiCad, a free program, and lives in <a href="https://github.com/pierreclr/opensearen/tree/main/hardware/electronics">hardware/electronics</a>. Its labels are in French for now. <a href="img/schematic.svg">View full size.</a></p>
<figure><a href="img/schematic.svg"><img src="img/schematic.svg" alt="Electronics schematic of the float at module level: batteries, metering, actuator driver, regulator, main board, audio board, sensors, antennas." style="display:block;width:100%;height:auto"></a></figure>
<h3>The principle, in motion</h3>
<p class="soft">The float never changes weight: it changes volume. The demonstration runs by itself; untick it to drive the tube by hand.</p>
<div class="wide"><iframe src="principle.html?lang=en" height="820" title="Animation of the principle" loading="lazy"></iframe></div>
<h3>The simulated float</h3>
<p class="soft">The program meant for the board really runs here, in a simulated world: the push of the water, the actuator, the pressure sensor, the batteries, the GPS, the modem, the server. Change its mission, cut the network, cause a leak. The physical constants are estimates: nothing has been measured yet. <a href="twin.html?lang=en">Open it full size.</a></p>
<div class="wide"><iframe src="twin.html?lang=en" height="960" title="The simulated float" loading="lazy" data-fixed></iframe></div>
<h3>The model, part by part</h3>
<p class="soft">Spin the float, cut the hull open, pull out the inner assembly. Each part says what it does, what it is made of, where to buy it and what remains to be checked.</p>
<div class="wide"><iframe src="model.html?lang=en" height="760" data-fixed title="3D model" loading="lazy"></iframe></div>
<p class="soft">Dimensions, the cutting list and all calculations are in <a href="plans.html">the plans</a> (in French for now).</p>

<h2 id="flotte">The fleet</h2>
<p>A single float tells a small story. What has value is the fleet: tens, then hundreds of identical floats, launched by different people, sharing their data, which the network helps to spread out, follow and pick up.</p>
<div class="wide"><canvas id="fleet" width="1760" height="880"></canvas></div>
<p class="soft">A sketch of the idea: the currents, speeds and figures in this animation are made up. White dots are measuring, orange ones are heading home because their batteries are low, red ones are waiting for a boat, grey ones are lost. A green circle marks a data upload.</p>
<h3>The fleet loop</h3>
<p class="soft">Each float that surfaces says where the water took it. The server uses that to correct its map of the currents, then chooses the next depth for each one.</p>
<figure><img src="img/loop.en.svg" alt="The fleet loop: floats send positions, sounds and measurements to the server; the server corrects the current map and sends each one a mission." style="display:block;width:100%;height:auto"></figure>
<h3>What is exchanged at each surfacing</h3>
<p class="soft">The network costs energy and a subscription: messages are tiny, except raw sound, which is chosen.</p>
<figure><img src="img/exchange.en.svg" alt="What is exchanged at each surfacing: state, detections and sound clips go up; acknowledgement and next mission come down." style="display:block;width:100%;height:auto"></figure>
<h3>What the fleet simulation says</h3>
<p class="soft">A thousand floats launched from seven ports through 2024, on the real currents of the north-western Mediterranean, driven by the project's server. At half battery it brings them back towards a port; a boat goes out up to 30 km.</p>
<div class="grid"><div class="card"><span class="big">50 %</span><b>One float in two comes back</b>with no current map at all: its own drift, measured at each surfacing, is enough to guide it.</div>
<div class="card"><span class="big">18 %</span><b>Nearly one in five runs aground</b>and 16 % leave the area studied. With perfectly known currents, groundings would fall to 8 %.</div>
<div class="card"><span class="big">3 in 4</span><b>The network answers</b>three surfacings out of four, for about a hundred bytes per float per day, sound excluded.</div>
<div class="card"><span class="big">no</span><b>Sharing drifts between neighbours does not help</b>: near the coast, the current changes too quickly from place to place. We expected the opposite.</div></div>
<p class="soft">One year, one area, a 4 km grid that sees the shore poorly, and a boat assumed to go out every time: these are orders of magnitude. The detail is in the repository.</p>
<div class="grid" style="margin-top:14px">{cards(fleet)}</div>
<h3>Who does what</h3>
<div class="grid"><div class="card"><b>The machine</b><ul>{li(machine)}</ul></div><div class="card"><b>The network</b><ul>{li(network)}</ul></div><div class="card"><b>The contributors</b><ul>{li(humans)}</ul></div></div>

<h2 id="ensemble">A project nobody does alone</h2>
<p>A float can be built in a garage. A fleet cannot. It takes people to assemble, others to test, to launch, to pick up, to say what deserves measuring, to open a pool or a data link. The project only succeeds if these players take it on together, and each must get something out of it.</p>
<div class="card"><table><tr><th>Who</th><th>What they bring</th><th>What they gain</th></tr>{rows(actors)}</table></div>
<p class="soft" style="margin-top:14px">None of these players has been approached yet: this page is there to prepare the discussion. Plans, code and test results will be in an open repository, where each team can propose its changes and see those of others.</p>

<h2 id="etat">Where we are, honestly</h2>
<div class="grid"><div class="card"><b>What is done</b><ul class="yes">{li(done)}</ul></div><div class="card"><b>What is not</b><ul class="no">{li(todo)}</ul></div></div>
<h3>What the simulations say to measure first</h3>
<p class="soft">The software is simulated end to end; six physical quantities remain estimates and carry almost all the uncertainty. In the order they should be settled:</p>
<div class="card"><table><tr><th>What</th><th>Why</th><th>How</th></tr>{rows(nexts)}</table></div>
<p class="soft" style="margin-top:14px">The project moves forward in simulation first, up to a version we believe is ready to be built. Then come a prototype in a pool, then in a lake, then at sea. No date is set.</p>
<h3>What a float does not do</h3>
<div class="card"><ul>{li(limits)}</ul></div>

<h2 id="questions">The open questions</h2>
<p>The project is at an embryonic stage. Before building, we are trying to settle as many questions as possible. If you know the answer to one of them, that is exactly the help we need.</p>
<div class="card"><table><tr><th>The question</th><th>What we know today</th><th>How we will find out</th></tr>{rows(questions)}</table></div>

<h2 id="cout">What a float costs</h2>
<div class="card"><table class="cost">{rows(costs)}</table>
<p style="margin:12px 0 0"><b>Total parts for one prototype: {euros(*cost.total())}.</b></p>
<p class="soft" style="margin:6px 0 0">{euros(*cost.total("relevé"))} come from prices read at sellers; the rest ({euros(*cost.total("estimé"))}) is estimated, as those parts are not chosen yet. The hydrophone is a model handmade in France, at €80; how it holds up at depth remains to be checked. Excluding shipping, tools and the data subscription. Replacing the 18 batteries costs {euros(cells[2] / 20 * 18, cells[3] / 20 * 18)}.</p></div>

<h2 id="chemin">The path</h2>
<p>The coast is the starting point, not the limit. What bounds the project at first is the link: as long as a float talks over the mobile network, it must stay within reach of land.</p>
<div class="grid">{cards(phases)}</div>
<p class="soft" style="margin-top:14px">No date is attached to these phases. Each begins when the previous one has proved itself.</p>

<h2 id="reve">The dream</h2>
<p>Nothing below is promised. It is what would be wonderful, if people and companies take up the project.</p>
<div class="grid">{cards(dream)}</div>

<div class="call" id="appel"><h2>We are looking for two or three people to get started</h2>
<p>The project truly starts when it is not carried by one person alone. Here is who is missing:</p>
<div class="grid">{cards(people)}</div>
<p style="margin:18px 0 0">Everything is open, under the MIT licence: plans, calculations, code, and the mistakes too. {CONTACT}</p></div>
"""
