# rust

[Français](README.md)

The software base of the project. No external crates.

| Crate | Role |
|---|---|
| `core` (`float-core`) | The float's decision logic, `no_std`, no allocation: dive phases, checks on orders received, fallback programme without network, alarms, duty-cycled listening. `pilot.rs` drives the actuator to hold a depth. `wire.rs` holds the messages (state, detection, mission) and their compact CBOR encoding. This is the code meant to run on the board. |
| `sim` (`float-sim`) | The virtual world around that logic: depth, batteries, network, server. `nc.rs` reads Copernicus current files, `sea.rs` holds the sea, `drift.rs` drifts a float on it. |
| `twin` (`float-twin`) | The simulated twin: the on-board code runs unchanged, inside a world simulated second by second (buoyancy, drag, actuator and its current, noisy pressure sensor, batteries, GPS, modem, server). Messages exchanged are the real bytes. Physical constants are estimates; nothing is measured. |

```sh
cargo test
cargo run --release                                   # five mission scenarios
cargo run --release -- drift surface.nc 30m.nc        # drift on real currents
cargo run --release -p float-twin --bin trace       # one dive of the simulated twin, second by second
```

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

Message signing, the server and its mission planner, a whole fleet correcting a shared current map, tides and resting on the seabed, and the board itself (ESP32-S3, which needs Espressif's Rust toolchain).
