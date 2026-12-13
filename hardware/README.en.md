# hardware

[Français](README.md)

The float on paper: dimensions, strength, mass, cost, energy. Plain Python 3, no dependencies. Comments and output are in French for now.

| File | What it answers | Run |
|---|---|---|
| `plans.py` | Dimensions of version 4, hull collapse pressure with and without stiffening rings, plunger force, clearances. Writes `docs/plans.html`. | `python3 hardware/plans.py` |
| `budget.py` | Mass of every part, ballast needed in fresh and salt water, how high it floats. | `python3 hardware/budget.py [cells] [hull length m] [rings]` |
| `cost.py` | Cost of one prototype in euros. Every line is either *relevé* (a price read at a vendor, with the source) or *estimé* (a hand-set range to replace). | `python3 hardware/cost.py` |
| `mission.py` | Data produced, air time, energy and battery life per day, by listening pattern and number of clips. | `python3 hardware/mission.py [dives per day]` |
| `schematic.py` | The module-level electronic schematic: writes the KiCad project in `electronics/`. Check: `kicad-cli sch erc electronics/opensearen.kicad_sch`. Picture: `kicad-cli sch export svg`. | `python3 hardware/schematic.py` |

Every consumption figure in `mission.py` and the 190 Wh of usable battery energy are estimates, not measurements. Nothing has been built.

**Safety:** pressure tests are done with water, never with compressed air. PVC shatters.
