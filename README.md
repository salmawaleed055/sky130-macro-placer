# SKY130 macro placer: CSCE 3304 Project 2, Option 2
Student A: Salma Elmarakby
Student B: Marina Nazeh

Places SKY130 `CF_SRAM_1024x32` arrays in a fixed floorplan: a quadratic-placement seed,
a sequence pair with orientations, sequence-pair packing and simulated annealing.
Python 3.10+, standard library only.

```bash
python3 run.py quad FP              # "name cx cy" per movable macro                 (Student B)
python3 run.py seed FP POINTS       # GP, GN, then "ORIENT name O" lines              (Student B)
python3 run.py pack FP SPFILE       # "name X Y ORIENT" per movable macro             (Student A)
python3 run.py eval FP PLACEMENT    # "HPWL n" then LEGAL / ILLEGAL                   (Student A)
python3 run.py place FP             # "name X Y ORIENT" for every macro, annealed     (Student A)
python3 run.py draw FP PLACEMENT    # SVG of the floorplan on standard output         (Student A)
```

| File | Owner | Contents |
|---|---|---|
| `macroplace/quad.py` | Marina Nazeh (B) | clique net model, linear system, Gaussian elimination, Φ |
| `macroplace/seed.py` | Marina Nazeh (B) | sequence pair from points, orientation choice |
| `macroplace/floorplan.py` | Salma Elmarakby (A) | `.fp` parser, orientations, pin transform |
| `macroplace/pack.py` | Salma Elmarakby (A) | sequence-pair packing with halo |
| `macroplace/evaluate.py` | Salma Elmarakby (A) | HPWL and legality |
| `macroplace/anneal.py` | Salma Elmarakby (A) | legal offset, simulated annealing, refinement (`place`) |
| `macroplace/draw.py` | Salma Elmarakby (A) | SVG visualisation |

- `experiments/`: report items and the alternatives study; see `experiments/README.md`.
- `tests_own/`: own tests (`python3 -m unittest discover -s tests_own -v`).
- `slides.pdf` (full deck) and `presentation.pdf` (10-minute talk).
- `AI_USE.md`: AI use, per student.

Grader: `python3 grade.py macro --sub /path/to/this/repo`.
