# Experiments

Code for the report items and the alternatives study. The grader runs only `run.py`; nothing here is used by it.
Run everything from the repository root with Python 3.10+. Results go to `experiments/results/`.
`V=option2_macro/tests/macro/visible` below means the public test inputs (any `.fp` file works).

| Script | Owner | What it does | Command |
|---|---|---|---|
| `gen_fp.py` | B | Generates COLS × ROWS SRAM-array floorplans (pads `south`, `split`, `lanes`, `random`; optional blockage and fixed macro) | `python3 experiments/gen_fp.py 4 4 --pads lanes --blockage > g4x4.fp` |
| `seed_vs_annealed.py` | A | **Report 1**: HPWL of the packed seed against the annealed placement, plus both SVGs | `python3 experiments/seed_vs_annealed.py $V/d4.fp --ref option2_macro/tests/macro/expected/d4.json` |
| `anneal_trace.py` | A | **Report 2**: HPWL against temperature for one annealing run (CSV + SVG) | `python3 experiments/anneal_trace.py $V/d4.fp --ref option2_macro/tests/macro/expected/d4.json` |
| `phi_vs_hpwl.py` | B | **Report 3**: where Φ (quadratic, at centres) and HPWL (linear, at pins) disagree | `python3 experiments/phi_vs_hpwl.py $V/d4.fp` |
| `seed_alternatives.py` | B | **Alternative (B)**: quadratic vs pad-centroid vs random seed, all through the same annealing | `python3 experiments/seed_alternatives.py $V/w2.fp $V/d4.fp experiments/results/g2x2.fp experiments/results/g4x4.fp experiments/viewer/cases/g8x8.fp` |
| `seed_scaling_plot.py` | B | Plots seed time and HPWL of the three seeds against the number of macros | `python3 experiments/seed_scaling_plot.py` |
| `lcs_pack.py` | A | **Alternative (A)**: LCS sequence-pair packing (Tang, Tian, Wong 2000) against the O(n²) packer, timing | `python3 experiments/lcs_pack.py` |
| `viewer/generate.py` | A | Builds the interactive `viewer/viewer.html` (see `viewer/README.md`) | `python3 experiments/viewer/generate.py $V/d4.fp` |

Own tests (not experiments): `python3 -m unittest discover -s tests_own -v` and `sh tests_own/check_seed.sh`.

## Outputs

- `results/seed_vs_annealed_d4.md`, `d4_seed_packed.svg`, `d4_annealed.svg`: Report 1
- `results/anneal_trace_d4.csv`, `anneal_trace_d4.svg`: Report 2
- `results/phi_vs_hpwl_d4.md`: Report 3
- `results/seed_alternatives.csv`, `seed_alternatives.md`, `seed_scaling.svg`: seed alternatives (B)
- `results/lcs_pack_timing.csv`, `lcs_pack_timing.svg`: packing alternative (A)
- `results/g2x2.fp`, `results/g4x4.fp`, `viewer/cases/g8x8.fp`: generated inputs

Annealing follows the wall clock, so HPWL after annealing can vary slightly between machines and runs.

## References

1. J. M. Kleinhans, G. Sigl, F. M. Johannes, K. J. Antreich, "GORDIAN: VLSI placement by quadratic programming and slicing optimization," *IEEE Trans. CAD*, 10(3):356–365, 1991.
2. H. Murata, K. Fujiyoshi, S. Nakatake, Y. Kajitani, "Rectangle-packing-based module placement," *Proc. ICCAD*, pp. 472–479, 1995.
3. X. Tang, R. Tian, D. F. Wong, "Fast evaluation of sequence pair in block placement by longest common subsequence computation," *Proc. DATE*, pp. 106–111, 2000.
4. R.-S. Tsay, E. S. Kuh, C.-P. Hsu, "PROUD: A sea-of-gates placement algorithm," *IEEE Design & Test of Computers*, 5(6):44–56, 1988.
5. H. Eisenmann, F. M. Johannes, "Generic global placement and floorplanning," *Proc. DAC*, pp. 269–274, 1998.
6. S. Kirkpatrick, C. D. Gelatt, M. P. Vecchi, "Optimization by simulated annealing," *Science*, 220(4598):671–680, 1983.
7. Y.-C. Chang, Y.-W. Chang, G.-M. Wu, S.-W. Wu, "B*-trees: A new representation for non-slicing floorplans," *Proc. DAC*, pp. 458–463, 2000.
