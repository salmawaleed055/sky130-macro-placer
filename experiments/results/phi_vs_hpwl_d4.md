# Report 3: where Phi and HPWL disagree, on d4

## 1. The same placements under both measures

| Placement | Phi (centres) | HPWL (pins) | Legal |
|---|---:|---:|---|
| Quadratic points (overlapping, not legal) | 6,471,833 | 60,130 | no |
| Packed seed | 208,836,947 | 204,702 | no |
| Annealed (final) | 39,147,351 | 83,174 | yes |

The quadratic points have the smallest Phi by construction, but they overlap. The legal annealed placement has a much larger Phi than the points, and the packed seed has a larger Phi and HPWL than both: Phi and HPWL agree that annealing improves on the packed seed, but they rank the illegal points and the legal result very differently.

## 2. Orientation: m0_0 kept at (487, 0) in the final placement, only its orientation changed

| Orientation | Phi | HPWL |
|---|---:|---:|
| N | 39,147,351 | 96,637 |
| S (final) | 39,147,351 | 83,174 |
| FN | 39,147,351 | 93,305 |
| FS | 39,147,351 | 86,506 |

Phi uses the macro centre, which does not move when the macro is flipped, so every orientation has the same Phi. HPWL uses the pins, which are all on one edge of an SRAM, so it changes.

## 3. Nets whose share of Phi and of HPWL differ most (final placement)

| Net | Weight | Objects | Share of Phi | Share of HPWL |
|---|---:|---:|---:|---:|
| din0h | 16 | 5 | 21.0 % | 13.9 % |
| dout0h | 16 | 2 | 8.8 % | 13.3 % |
| din0l | 16 | 5 | 23.9 % | 19.8 % |
| dout0l | 16 | 2 | 6.4 % | 10.4 % |
| rd0_1l | 16 | 2 | 2.0 % | 5.0 % |
| rd0_2l | 16 | 2 | 4.2 % | 6.9 % |

Phi squares distances, so one long connection dominates it; HPWL grows linearly. Phi also adds every pair of a k-object net (the clique), while HPWL only counts the bounding box, so wide nets such as the address bus weigh differently in the two measures.
