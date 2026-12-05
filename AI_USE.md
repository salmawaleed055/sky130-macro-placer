# AI use

Tool for every entry: Claude (Claude Opus 5.5). 

AI was used only for reading inputs, printing output, test scripts, input generators, `draw`, everything in `experiments/`, and the slide wording and layout. 



## Salma Elmarakby (Student A)

| Date | Tool | What was asked | What was kept |
|---|---|---|---|
| 2026-11-18 | Claude Opus 5.5 | Help with the input side of the `.fp` parser (tokens, comments) and reading/printing placements, and the `run.py` command wiring | `tokens`, `parse`, `read_placement`, `format_placement` in `floorplan.py`, and the command wiring in `run.py`, reviewed by me |
| 2026-11-20 | Claude Opus 5.5 | Help writing the SVG visualisation (`draw`) | `macroplace/draw.py` |
| 2026-11-29 | Claude Opus 5.5 | Help writing the HPWL-against-temperature logging and plot script | `experiments/anneal_trace.py`. Results from my own runs |
| 2026-12-02 | Claude Opus 5.5 | Help writing the Report 1 script, the LCS packing experiment, and drawing placements that leave the core | `experiments/seed_vs_annealed.py`, `experiments/lcs_pack.py`, the `draw.py` change |
| 2026-12-03 | Claude Opus 5.5 | Help building the interactive floorplan viewer: the frontend web app (layout, styling, playback controls, inspect and results views) and the script that fills it with our run data | `experiments/viewer/` (template.html, viewer.html, generate.py, README). The placements and numbers it shows come from our own runs |
| 2026-12-03 – 2026-12-04 | Claude Opus 5.5 | Slide design for our presentation: layout, visual style, colours and wording of the slides I present | The slide designs in `presentation.pdf` / `slides.pdf`. Numbers, pictures and conclusions from our own runs |






## Marina Nazeh (Student B)

| Date | Tool | What was asked | What was kept |
|---|---|---|---|
| 2026-11-19 | Claude Opus 5.5 | Help with the input/output helpers for quad: formatting the points (4 decimals, no trailing zeros, "-0" as "0") and reading a points file | `fmt`, `format_points`, `read_points` in `quad.py`, `format_seed` in `seed.py`, reviewed and adjusted by me |
| 2026-11-20 | Claude Opus 5.5 | How to register the `quad` and `seed` commands in `run.py` | The `cmd_quad` / `cmd_seed` wiring in `run.py` |
| 2026-11-29 | Claude Opus 5.5 | Help writing a generator for 2×2, 4×4 and 8×8 SRAM-array floorplans with different pad layouts, blockages and fixed macros | `experiments/gen_fp.py`, checked against the public `.fp` format |
| 2026-11-30 – 2026-12-01 | Claude Opus 5.5 | Help writing test scripts: an edge-case floorplan, a shell check script, and unit tests for the seed tie rules | `tests_own/edge.fp`, `tests_own/check_seed.sh`, `tests_own/test_seed.py`. The expected tie behaviour comes from the handout |
| 2026-12-02 | Claude Opus 5.5 | Help writing the experiment scripts for Report 3 (Φ against HPWL) and the seed alternatives (centroid and random seeds through the same annealing) | `experiments/phi_vs_hpwl.py`, `experiments/seed_alternatives.py`. Results from my own runs |
| 2026-12-03 – 2026-12-04 | Claude Opus 5.5 | Slide design for our presentation: layout, visual style, colours and wording of the slides I present, and the frontend viewer's results view of my seed experiments | The slide designs in `presentation.pdf` / `slides.pdf`. Numbers, pictures and conclusions from our own runs |
| 2026-12-04 | Claude Opus 5.5 | Review the repository against the handout for missing items; review the presentation; write interview Q&A and study notes on my module | The checklist, the presentation comments and the study notes (not in the repository) |
| 2026-12-04 | Claude Opus 5.5 | `experiments/README.md`, the README update, this file's layout, `.gitignore`, `experiments/seed_scaling_plot.py`, using the printed points in the report scripts, adding 8×8 to the seed alternatives, and slide wording and layout for `slides.pdf` / `presentation.pdf` | All listed files. The experiments were re-run by us |
