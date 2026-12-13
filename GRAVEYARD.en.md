# The graveyard

Ideas we tried or considered, then dropped, and why. Before proposing a change, check that it is not already here. A buried idea can come back: say what has changed since. · [Français](GRAVEYARD.md)

## Changing buoyancy

| Idea | Why it was dropped |
|---|---|
| Two 60 ml syringes driven by a stepper motor and a lead screw (first sketch) | Many small parts to make and align, little volume, and water entering the hull on every dive. |
| Bolted lid, sealed piston in a cylinder (version 1) | A piston seal to make, a lid to drill and bolt: too much handiwork and too many possible leaks. |
| 32 mm cylinder out of the bottom, fluid pushed into an outer bladder, inner-tube sleeves (version 2) | The bladder and its covers are soft handmade parts, fragile at sea, and the fluid circuit adds fittings. |
| Off-the-shelf actuator pushing a piston in contact with water (version 3) | It still needed a piston and its seal. The plunger tube removes both: the tube itself displaces the water. |
| A tube open at the bottom, full of air | Trapped air shrinks with depth: the volume changes by itself and the float becomes unstable. |
| A hollow plunger tube closed by a cap | If it floods, the float gets heavier without anyone knowing. Filled, it has no void to flood, and it becomes the sensor carrier. |
| Propulsion, propeller, rudder | Founding principle: the float only goes up and down. Anything more costs energy, hull penetrations and failures. |

## The hull

| Idea | Why it was dropped |
|---|---|
| 90 mm hull | The off-the-shelf actuator does not fit alongside the batteries. The 90 mm union only exists in a lower pressure class at the supplier we checked. |
| Double hull, 110 mm inside 140 mm, resin in between | About 9 kg of hull to hold over 400 bar: far beyond the need. Rings glued every 18 cm are enough for 80 m. Kept in reserve for great depths. |
| A second screwed opening at the bottom, to change batteries | Every opening that can be undone is a possible leak. We aim for loading from the top, through the one existing opening. |
| Pressure testing with compressed air | Dangerous with PVC, which shatters. Tests are done with water. |

## Energy

| Idea | Why it was dropped |
|---|---|
| Rechargeable lithium batteries | They need a charger and protection electronics, and shipping them is regulated. Alkaline D cells are sold everywhere and can be swapped on a quay. |
| Solar panel | The float spends most of its time under water, and a panel is one more part outside the hull. |
| Three groups of 6 cells, used one after another | A group of 6 drops below 6.5 V, the actuator driver's minimum, long before it is empty: only a fraction of the energy would be used. All 18 cells in one series string stay above it to the end, and the switching board disappears. |
| 24 cells | The actuator takes part of the cross-section: there is room for 18. |

## Listening and sensors

| Idea | Why it was dropped |
|---|---|
| A bare piezo disc in resin as the only microphone | Listening is the point of the project: we start from a commercial hydrophone. Homemade remains an option for later; published designs exist. |
| Geophone, microphone inside the hull | They gave nothing the hydrophone does not give better. |
| Hydrophone with XLR output | Those versions usually need 48 V, awkward to produce from batteries. |
| Using the GPS or radio antenna as an underwater radar | Radio waves do not travel through sea water. Under water there is only sound. |
| Estimating position under water with an inertial unit | The float is carried by the water: there is no acceleration to measure, and the calculation drifts by kilometres within minutes. We interpolate between two GPS fixes. |
| Measuring pH or oxygen | Cheap sensors drift; good ones cost more than the whole float. |

## Data and software

| Idea | Why it was dropped |
|---|---|
| Sending all the sound over the network | A six-hour dive weighs about 4 GB. Even 500 clips a day need six hours of transmission with the planned modem. We send fingerprints and a selection of clips. |
| Recognising individual animals on board | The catalogue of animals lives on the server, and a float only knows what it heard itself. On board: detect, cut, trace the fingerprint. |
| Listening continuously on the main board | About three weeks of battery life instead of nearly three months. |
| Arduino-style C++ firmware | With Rust, the same code runs on board, in the simulator and in a web page. |
| MQTT | It is made for permanent links; ours lasts a few minutes a day. One HTTPS exchange per surfacing. |
| NetCDF or HDF5 libraries to read currents | They pull in C code and a build tool. The files we use are simple: a small hand-written reader is enough. |
| A current map alone to guide a float | In simulation, a three-day-old map does worse than not trying. It has to be corrected with measured drift. |

## The project

| Idea | Why it was dropped |
|---|---|
| Relying on recovery to get the data back | That is where most losses will be. Data must travel over the network; recovery is for getting the machine back. |
| Funding through royalties on revenue | An open, non-profit project has no revenue to share. |
| The names Ludion, Sears, SeaStarLink | The first means nothing to anyone; the other two are, or contain, well-known trademarks. |
