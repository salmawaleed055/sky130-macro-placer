# Seed alternatives: quadratic against centroid and random

Each seed runs through the same `anneal.place` with a 10 s budget, 3 runs with random seeds 1..3. HPWL relative to the quadratic seed on the same floorplan is in brackets.

| Floorplan | Macros | Seed | Seed time (ms) | Packed HPWL | Best after annealing | Median after annealing | Legal |
|---|---:|---|---:|---:|---:|---:|---|
| w2 | 2 | quadratic | 0.21 | 63,743 (1.00x) | 55,753 (1.00x) | 55,753 (1.00x) | yes |
| w2 | 2 | centroid | 0.3 | 63,743 (1.00x) | 55,753 (1.00x) | 55,753 (1.00x) | yes |
| w2 | 2 | random | 0.03 | 97,919 (1.54x) | 55,753 (1.00x) | 55,753 (1.00x) | yes |
| d4 | 6 | quadratic | 0.33 | 204,714 (1.00x) | 83,174 (1.00x) | 83,174 (1.00x) | yes |
| d4 | 6 | centroid | 0.27 | 204,504 (1.00x) | 83,174 (1.00x) | 83,174 (1.00x) | yes |
| d4 | 6 | random | 0.02 | 145,046 (0.71x) | 83,209 (1.00x) | 83,414 (1.00x) | yes |
| g2x2 | 7 | quadratic | 0.42 | 198,623 (1.00x) | 93,222 (1.00x) | 93,222 (1.00x) | yes |
| g2x2 | 7 | centroid | 0.31 | 221,385 (1.11x) | 93,222 (1.00x) | 93,222 (1.00x) | yes |
| g2x2 | 7 | random | 0.02 | 191,793 (0.97x) | 93,222 (1.00x) | 93,222 (1.00x) | yes |
| g4x4 | 21 | quadratic | 2.04 | 801,781 (1.00x) | 395,269 (1.00x) | 406,052 (1.00x) | yes |
| g4x4 | 21 | centroid | 0.89 | 932,613 (1.16x) | 386,233 (0.98x) | 437,307 (1.08x) | yes |
| g4x4 | 21 | random | 0.04 | 1,631,393 (2.03x) | 395,310 (1.00x) | 400,905 (0.99x) | yes |
| g8x8 | 73 | quadratic | 26.27 | 4,308,535 (1.00x) | 2,755,684 (1.00x) | 2,821,726 (1.00x) | yes |
| g8x8 | 73 | centroid | 5.17 | 6,179,056 (1.43x) | 2,636,029 (0.96x) | 2,969,255 (1.05x) | yes |
| g8x8 | 73 | random | 0.12 | 9,440,420 (2.19x) | 2,409,072 (0.87x) | 2,707,139 (0.96x) | yes |
