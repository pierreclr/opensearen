# OpenSearen

**An open-source float anyone can build, to listen to the sea and measure it.** · [Français](README.md)

A length of plumbing pipe, an electric actuator, store-bought batteries and a hydrophone. It cannot steer: it only goes up and down. It dives, listens and measures, then comes back up to say where it is and send what it heard.

> **Status: design stage.** Nothing has been bought, built or put in water yet. Everything here is drawings, calculations and simulation. Figures marked *estimated* have not been measured.

![One dive, from the surface and back](docs/img/cycle.en.svg)

**Project site: https://pierreclr.github.io/opensearen/en.html** ([in French](https://pierreclr.github.io/opensearen/))

## Why

Oceanographers have thousands of floats in the open ocean, built to dive to 2,000 m. They do not work in shallow coastal water. A few low-cost floats exist, nearly all for temperature and salinity, built one at a time in labs. We found none that listens, and none designed to be built in numbers and run as a fleet.

The goal: **listen to the sea and measure it, starting with the coasts, with floats simple enough to be built, launched and relaunched by a high school, a sailing club or a curious person — and turn what they record into an open archive of raw underwater sound.**

## How it works

| | |
|---|---|
| <img src="docs/img/cut.svg" width="420" alt="Cross-section of the float, version 4"> | **It never changes weight; it changes volume.** A 32 mm tube slides in and out through the bottom of the hull. Out: more volume, the float rises. In: less volume, it sinks.<br><br>**Hull:** 110 mm pressure PVC pipe, glued fittings, one hand-tightened union to open it.<br>**Energy:** 18 alkaline D cells in series, which also act as ballast.<br>**Brain:** an ESP32 board with a cellular modem and GPS.<br>**Ears:** a hydrophone hanging under the sliding tube.<br><br>About 1.3 m tall, 12 kg, working depth 30 m. Parts cost: 517 to 708 € (347–378 € from prices read at vendors, the rest estimated).<br><br>*(Labels on the drawing are in French for now.)* |

## A fleet, not a float

One float tells a small story. The value is in many identical floats, launched by different people, sharing their data.

```mermaid
flowchart LR
    F["Float<br/>float-core (Rust)"] -- "state, profiles, detections, sound clips" --> S["Server<br/>current map, mission planner"]
    S -- "next mission: depth, duration, listening" --> F
    S --> M["Open map and archive"]
    P["People<br/>schools, sailing clubs, research boats"] -- "build, launch, recover, relaunch" --> F
    S -- "this float needs picking up near you" --> P
```

With no motor, a float can still choose its depth, and currents differ with depth. On real 2024 currents for the north-western Mediterranean, the surface and the 30 m layer differ by 7 cm/s on average, about 6 km a day of leeway. In simulation that is enough for a float low on batteries to reach a pick-up point about 4 times out of 10 when the server corrects its course from the drift the float just measured (see [`rust/`](rust/README.en.md)). That figure has serious caveats, listed there.

## What is in this repository

| Folder | What it holds |
|---|---|
| [`docs/`](docs/README.en.md) | The project site (French): principle animation, 3D model you can take apart, drawings, fleet animation. Open `docs/index.html`. |
| [`hardware/`](hardware/README.en.md) | Dimensions, hull strength, mass and trim, cost per part, daily energy and data budget. Plain Python, no dependencies. |
| [`rust/`](rust/README.en.md) | `float-core`: the float's decision logic and messages, the same code on the board and in simulation. `float-twin`: the full simulated float. `float-server`: the fleet server. `float-sim`: the fleet on real currents. No external crates. |
| [`GRAVEYARD.en.md`](GRAVEYARD.en.md) | Ideas we tried or considered and dropped, and why. **Read it before proposing a change.** |

## Try it

```sh
python3 hardware/cost.py        # cost of one prototype, part by part
python3 hardware/budget.py      # mass, ballast, how it floats
python3 hardware/mission.py     # data and energy per day, battery life
python3 docs/build.py           # rebuild the site, then open docs/index.html

cd rust
cargo test                      # the float's logic and messages
cargo run --release             # five mission scenarios
cargo run --release -- drift surface.nc 30m.nc   # drift on real currents (see rust/README.en.md)
```

## Open questions

The project is an embryo. These are not solved, and help on any of them is exactly what we need:

- Does the seal hold when the tube slides through it? It is a fitting made for a pipe that does not move. This is the main technical bet.
- How deep does an 80 € hydrophone survive, and how well does it trace dolphin whistles?
- How long do the batteries really last? From the simulation: 47 to 75 days listening ten minutes an hour, three to four weeks listening continuously (see [`rust/`](rust/README.en.md)).
- How many floats come back? In simulation a third or more run aground.
- Is it legal to let a float drift, and where?

The full list, with what we know and how we will find out, is on the site.

## Who it takes

Nobody can do this alone. It needs schools to build and test, pools to run first trials, sailors to launch and recover, researchers to say what is worth measuring, and people who write software. If that is you, open an issue.

## Data and licence

Code, drawings and documents are under the [MIT licence](LICENSE). Simulations of drift use the Mediterranean Sea Physics Reanalysis from the E.U. Copernicus Marine Service (doi:10.48670/mds-00375); the data files are not in this repository.
