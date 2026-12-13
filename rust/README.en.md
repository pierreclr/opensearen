# rust

[Français](README.md)

The software base of the project. No external crates.

| Crate | Role |
|---|---|
| `core` (`float-core`) | The float's decision logic, `no_std`, no allocation: dive phases, checks on orders received, fallback programme without network, alarms, duty-cycled listening. `pilot.rs` drives the actuator to hold a depth. `wire.rs` holds the messages (state, detection, mission) and their compact CBOR encoding. This is the code meant to run on the board. |
| `sim` (`float-sim`) | The virtual world around that logic: depth, batteries, network, server. `nc.rs` reads Copernicus current files, `sea.rs` holds the sea, `drift.rs` drifts a float on it. |
| `twin` (`float-twin`) | The simulated twin: the on-board code runs unchanged, inside a world simulated second by second (buoyancy, drag, actuator and its current, noisy pressure sensor, batteries, GPS, modem, server). Messages exchanged are the real bytes. Physical constants are estimates; nothing is measured. |
| `server` (`float-server`) | The network side: receives the state of each surfacing float, refuses replayed or malformed messages, derives the drift it went through, corrects its current map and replies with the next mission. A small test HTTP server comes with it (`cargo run -p float-server`), with no encryption or signature: development only. |

```sh
cargo test
cargo run --release                                   # five mission scenarios
cargo run --release -- drift surface.nc 30m.nc        # drift on real currents
cargo run --release -p float-twin --bin trace       # one dive of the simulated twin, second by second
```

## Batteries: what the full simulation says

`cargo run --release -p float-twin --bin budget` runs the twin for five days per mission and counts energy item by item, in Wh per day:

| Repeated mission | Sleep | Listening | Modem and GPS | Actuator | Total | Battery life |
|---|---|---|---|---|---|---|
| 15 m, 6 h, listening 10 min per hour | 0.6 | 1.2 | 0.4 | 1.6 | 3.9 | 47 to 75 days |
| 15 m, 6 h, listening continuously | 0.6 | 7.2 | 0.6 | 1.6 | 10.0 | 18 to 29 days |
| 25 m, 6 h, listening 10 min per hour | 0.6 | 1.2 | 0.4 | 4.1 | 6.4 | 28 to 46 days |
| 15 m, 6 h, no listening | 0.6 | 0 | 0 | 1.6 | 2.3 | 79 to 127 days |

Battery life is for 18 D cells, between a cautious assumption (190 Wh) and the manufacturer's data sheet (about 300 Wh: 14.3 Ah per cell down to 1.0 V).

What the simulation taught us:

- **The actuator is the first or second consumer**, where we counted it as almost nothing. Holding a depth takes small corrections for the whole mission.
- **Control matters more than batteries.** A first version, correcting once a second, spent 17 Wh a day in the actuator: ten days of battery life. Five finer corrections a second: 1.6 Wh.
- **Sleep is not free**: the regulator draws 1 mA all the time, 0.5 Wh a day at 21 V.
- **18 cells in one series string**, not three groups of 6: see the graveyard.

Still estimated, and weighing heavily: the actuator's real current, how much the hull shrinks under pressure (it sets the effort needed to hold a depth), the board's consumption while listening, the cells' real capacity under short current peaks.

## The fleet: what the simulation says

`cargo run --release -p float-sim -- fleet surface.nc 30m.nc 1000` launches a thousand floats from seven ports through 2024, on real currents. The real server drives them with the real messages; each float checks the order it receives with the on-board logic, drifts in the chosen layer and spends the energy measured on the full simulated float. At half battery the server brings it back towards a port; a boat goes out up to 30 km.

| What the server knows about currents | Recovered | Aground | Left the area | Flat at sea |
|---|---|---|---|---|
| Nothing: each float learns from its own drift | 50 % | 18 % | 16 % | 17 % |
| Nothing, and drifts are shared between neighbours | 48 % | 21 % | 16 % | 14 % |
| A three-day-old map, corrected by each float's drift | 52 % | 20 % | 16 % | 13 % |
| Exact currents (ceiling, impossible in practice) | 63 % | 8 % | 17 % | 12 % |

What we take from it:

- **One float in two comes back** with no current map at all: its own drift, measured at each surfacing, is enough to guide it. A three-day-old map adds almost nothing.
- **Sharing drifts between neighbours does not help**, contrary to what we hoped: the farther we share, the more floats run aground (51 % recovered sharing within 5 km, 47 % within 80 km). Near the coast the current changes too quickly from place to place.
- **Knowing currents better would mostly avoid groundings**: 8 % with exact currents, against 18 to 21 %.
- **The network is there three surfacings out of four**, and the link weighs about a hundred bytes per float per day, sound excluded.
- **A mission lasts three to four weeks** with dives to 30 m, which are costly for the actuator.

Caveats: one year, one area, which 16 % of floats leave; a 4 km grid that sees the shore poorly; floats spread over 250 days, so rarely close to each other; a light float model, not the full twin; "recovered" assumes a boat goes out every time.

## Real currents

`drift` needs two files from the Copernicus Marine Service, product *Mediterranean Sea Physics Reanalysis* (doi:10.48670/mds-00375), dataset *Currents, daily*: one at 1 m depth, one at 30 m, same area and period. A free account is required; the files are not in this repository. We used 41–44.5 °N, 2.5–10 °E, the year 2024.

`nc.rs` is a minimal reader for exactly that kind of file (contiguous, uncompressed float arrays). It refuses anything else rather than misread it.

## What the drift experiment says, and what it does not

133 launches per case, 82-day missions, 16 pick-up ports, boats willing to go 30 km:

| What the server knows | Floats reaching a pick-up point |
|---|---|
| Exact currents (impossible in practice) | 59 % |
| A three-day-old map, uncorrected | 8 % |
| That map, corrected at each surfacing by measured drift | 40 % |
| No map, measured drift only | 41 % |
| For reference: not trying to return | 16 % |

Caveats:

- One year, one area.
- 27 to 66 % of floats run aground depending on the case. The 4 km grid sees the shoreline poorly, so part of that is the model.
- 12 to 31 % leave the downloaded area; their fate is unknown.
- The "three-day-old map" is a crude stand-in for a real forecast, and its 8 % is suspiciously low: to be re-checked.
- Battery life (82 days) is an estimate.

## Not there yet

Message signing and encryption, receiving detections and sound on the server, tides and resting on the seabed, the full twin talking to the server, and the board itself (ESP32-S3, which needs Espressif's Rust toolchain).
