# SKY130 macro placer — CSCE 3304 Project 2, Option 2

Macro placement of SKY130 SRAM arrays in a fixed floorplan.
Python 3.10+, standard library only.

```bash
python3 run.py pack FP SPFILE       # "name X Y ORIENT" per movable macro
python3 run.py eval FP PLACEMENT    # "HPWL n" then LEGAL / ILLEGAL
```

- `macroplace/floorplan.py`: `.fp` parser, orientations, pin transform
- `macroplace/pack.py`: sequence-pair packing
- `macroplace/evaluate.py`: HPWL and legality

