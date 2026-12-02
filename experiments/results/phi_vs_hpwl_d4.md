# Report 3: where Phi and HPWL disagree, on d4

## 1. The same placements under both measures

| Placement | Phi (centres) | HPWL (pins) | Legal |
|---|---:|---:|---|
| Quadratic points (overlapping, not legal) | 6,471,833 | 59,966 | no |
| Packed seed | 208,836,947 | 204,714 | no |
| Annealed (final) | 39,147,351 | 83,174 | yes |

The quadratic points have the smallest Phi by construction, but they overlap. Annealing lowers HPWL while Phi goes up: the two objectives rank the placements differently.

## 2. Orientation: m0_0 kept at (487, 357) in the final placement, only its orientation changed

| Orientation | Phi | HPWL |
|---|---:|---:|
| N | 39,147,351 | 86,506 |
| S | 39,147,351 | 106,813 |
| FN (final) | 39,147,351 | 83,174 |
| FS | 39,147,351 | 110,145 |

Phi uses the macro centre, which does not move when the macro is flipped, so every orientation has the same Phi. HPWL uses the pins, which are all on one edge of an SRAM, so it changes.

## 3. Nets whose share of Phi and of HPWL differ most (final placement)

| Net | Weight | Objects | Share of Phi | Share of HPWL |
|---|---:|---:|---:|---:|
| din0h | 16 | 5 | 21.0 % | 13.9 % |
| dout0h | 16 | 2 | 8.8 % | 13.3 % |
| din0l | 16 | 5 | 23.9 % | 19.8 % |
| dout0l | 16 | 2 | 6.4 % | 10.4 % |
| rd0_2l | 16 | 2 | 4.2 % | 6.9 % |
| addr | 10 | 5 | 12.0 % | 9.2 % |

Phi squares distances, so one long connection dominates it; HPWL grows linearly. Phi also adds every pair of a k-object net (the clique), while HPWL only counts the bounding box, so wide nets such as the address bus weigh differently in the two measures.
