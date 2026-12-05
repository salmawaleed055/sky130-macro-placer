# Floorplan viewer

A browser viewer for the macro placer. It replays real annealing runs on SKY130 `CF_SRAM_1024x32` arrays, lets you inspect every macro and net, and shows the results of every experiment in this folder.

Open `viewer.html` in any browser. It is a single file and needs no server or install. Without internet it falls back to the system fonts.

![Final placement of an 8×8 array, 73 macros](screenshots/final-8x8.png)

## Placement view

The numbered index on the left follows the placement flow, and each step shows its own wirelength:

1. **Quadratic points**: each movable macro centred on its quadratic-placement point, with Φ.
2. **Packed seed**: the sequence pair built from those points, packed from the origin. On d4 it sticks out of the core.
3. **Annealing**: a replay of the run. Press play, drag the slider, or click the chart to jump to any moment.
4. **Final**: the placement after annealing and the clean-up pass.

The tiles under the index give the floorplan's headline numbers: the final wirelength against the reference (or how much of the core the macros cover), how much shorter than the seed it is, and the annealing moves tried.

The side panel shows the HPWL, whether the placement is legal, how it compares with the reference and the 1.25× bound, and the longest nets. Hover a macro or a net to inspect it: the net's bounding box is drawn and its HPWL shown.

![Annealing replay on the 4×4 array](screenshots/annealing-4x4.png)

![Inspecting a macro on d4](screenshots/inspect-d4.png)

![Packed seed on d4, outside the core](screenshots/seed-d4.png)

Floorplans built into the page:

| Floorplan | Macros | Seed packed | Final HPWL | Reference | Legal |
|---|---:|---:|---:|---:|---|
| d4 | 6 | 204,714 | 83,174 | 83,174 | yes |
| w2 | 2 | 63,743 | 55,753 | 66,667 | yes |
| g2x2 | 7 | 198,623 | 93,222 | | yes |
| g4x4 | 21 | 801,781 | 380,578 | | yes |
| g8x8 | 73 | 4,308,535 | 2,233,756 | | yes |

g2x2 and g4x4 are the generated floorplans in `experiments/results`; g8x8 is in `cases/`, made with `python3 experiments/gen_fp.py 8 8 --pads lanes`.

## Results view

Switch to **Results** at the top, or open `viewer.html#results`. Every chart and table is read from `experiments/results` when the page is built:

| # | Finding | From | Owner |
|---|---|---|---|
| 01 | Seed against annealed HPWL on d4 | `seed_vs_annealed_d4.md` | Salma (A) |
| 02 | HPWL against temperature | `anneal_trace_d4.csv` | Salma (A) |
| 03 | Where Φ and HPWL disagree | `phi_vs_hpwl_d4.md` | Marina (B) |
| 04 | Quadratic, centroid and random seeds | `seed_alternatives.csv` | Marina (B) |
| 05 | O(n²) against LCS packing | `lcs_pack_timing.csv` | Salma (A) |

![Results: reports](screenshots/results-reports.png)

![Results: seed alternatives and LCS packing](screenshots/results-alternatives.png)

## Controls

| Action | How |
|---|---|
| Play or pause the annealing | Play button, or Space |
| Step one frame | Left and right arrow keys |
| Jump to a moment | Drag the slider or click the chart |
| Zoom | Scroll, or the + and − buttons |
| Pan | Drag the floorplan |
| Fit to view | Fit button, or double-click |
| Layers | Nets, Pins, Halos, Names, Points, Paths (the route each macro took while annealing) |
| Playback speed | ½×, 1×, 2×, 4× |
| Your own floorplan | Open floorplan, then pick a `.fp` file and a placement file together |

The page works down to phone width; there the title turns horizontal and the panels stack.

<img src="screenshots/phone.png" alt="Phone layout" width="260">

## Colours

| Item | Colour |
|---|---|
| SRAM, decoder or read mux | Pale pink block, magenta outline |
| Fixed macro | Grey block |
| Blockage | Burnt orange, dashed |
| Pad | Amber square |
| N-frame origin (shows the orientation) | Indigo corner |
| 16-bit data bus | Indigo line |
| Address | Teal line |
| Control and enables | Dusty mauve line |

Line width grows with the bus width.

## Rebuilding the page

From the repository root:

```bash
T=../option2_macro/tests/macro
python3 experiments/viewer/generate.py --budget 20 \
  $T/visible/d4.fp:ref=$T/expected/d4.json \
  $T/visible/w2.fp:ref=$T/expected/w2.json \
  experiments/results/g2x2.fp experiments/results/g4x4.fp \
  experiments/viewer/cases/g8x8.fp
```

`T` is wherever the course's `tests/macro` folder sits on your machine. Each floorplan takes about the budget in seconds.

| Option | Meaning | Default |
|---|---|---|
| `FP` | floorplan; add `:ref=FILE.json` to show its reference | |
| `--budget` | seconds of annealing per floorplan | 20 |
| `--frames` | frames recorded per run | 240 |
| `--code` | folder holding the `macroplace` package | this repository |
| `--results` | folder with the experiment results | `experiments/results` |
| `--out` | output file | `experiments/viewer/viewer.html` |

Python 3.12 and later add floating-point numbers slightly differently, which can change the seed on symmetric arrays; the page in this folder was built with Python 3.10/3.11, like the results files.

## Files

| File | Purpose |
|---|---|
| `viewer.html` | the viewer, with the data built in |
| `template.html` | the viewer without data |
| `generate.py` | runs the placer, reads the results and builds `viewer.html` |
| `cases/g8x8.fp` | the 8×8 array |
| `screenshots/` | the pictures in this README |
