# Report 1: seed against annealed HPWL on d4

| Placement | HPWL | Status |
|---|---:|---|
| Packed seed (quad, seed, pack from the origin) | 204,714 | not legal: m0_3 leaves the core |
| Packed seed slid to its best legal spot | | does not fit the core |
| After annealing and clean-up (51.1 s) | 83,174 | legal |

Reference seed HPWL: 199,441. Ours: 204,714 (1.026 x).
Reference HPWL: 83,174. Bound (1.25 x): 103,967. Ours: 83,174 (1.000 x).
Annealing cut HPWL by 59.4 % against the packed seed (2.46 x shorter).

Orientations, seed against final:

| Macro | Seed | Final |
|---|---|---|
| dec | FN | FE |
| m0_0 | N | S |
| m0_1 | N | FN |
| m0_2 | N | N |
| m0_3 | N | FS |
| mux0 | E | FN |

Pictures: `d4_seed_packed.svg` and `d4_annealed.svg`.
