# Seed alternatives: quadratic against centroid and random

Each seed runs through the same `anneal.place` with a 10 s budget, 3 runs with random seeds 1..3. HPWL relative to the quadratic seed on the same floorplan is in brackets.

| Floorplan | Macros | Seed | Seed time (ms) | Packed HPWL | Best after annealing | Median after annealing | Legal |
|---|---:|---|---:|---:|---:|---:|---|
| w2 | 2 | quadratic | 0.16 | 63,743 (1.00x) | 55,753 (1.00x) | 55,753 (1.00x) | yes |
| w2 | 2 | centroid | 0.13 | 63,743 (1.00x) | 55,753 (1.00x) | 55,753 (1.00x) | yes |
| w2 | 2 | random | 0.02 | 97,919 (1.54x) | 55,753 (1.00x) | 55,753 (1.00x) | yes |
| d4 | 6 | quadratic | 0.34 | 204,714 (1.00x) | 83,174 (1.00x) | 83,174 (1.00x) | yes |
| d4 | 6 | centroid | 0.35 | 204,504 (1.00x) | 82,154 (0.99x) | 82,189 (0.99x) | yes |
| d4 | 6 | random | 0.02 | 145,046 (0.71x) | 82,166 (0.99x) | 82,406 (0.99x) | yes |
| g2x2 | 7 | quadratic | 0.43 | 198,623 (1.00x) | 93,222 (1.00x) | 93,222 (1.00x) | yes |
| g2x2 | 7 | centroid | 0.33 | 221,385 (1.11x) | 93,222 (1.00x) | 93,222 (1.00x) | yes |
| g2x2 | 7 | random | 0.02 | 191,793 (0.97x) | 93,222 (1.00x) | 93,222 (1.00x) | yes |
| g4x4 | 21 | quadratic | 1.84 | 801,781 (1.00x) | 387,417 (1.00x) | 395,214 (1.00x) | yes |
| g4x4 | 21 | centroid | 1.98 | 932,613 (1.16x) | 389,855 (1.01x) | 396,930 (1.00x) | yes |
| g4x4 | 21 | random | 0.05 | 1,631,393 (2.03x) | 393,919 (1.02x) | 396,722 (1.00x) | yes |
