"""Generate SRAM-array floorplans in the course .fp format.

An array is COLS lanes wide (each lane is 32 bits) and ROWS banks deep.
Macros are named m{lane}_{bank}, like the public w2.fp and d4.fp.
With ROWS > 1 there is a decoder (dec) and one read mux per lane (mux{lane}).

usage:
    python3 experiments/gen_fp.py COLS ROWS [--pads south|split|lanes|random]
                                  [--blockage] [--fixed] [--seed N] > out.fp
"""
import argparse
import math
import random

SRAM_W, SRAM_H = 388, 307
SRAM_PINS = [("di_l", 93), ("do_l", 95), ("ad", 189), ("en", 204),
             ("ctl", 214), ("do_h", 293), ("di_h", 295)]
HALO = 10
SIDES = ["S", "E", "N", "W"]


def core_side(cols, rows):
    """A square core with about 1.7x the SRAM area, rounded up to 10."""
    area = cols * rows * SRAM_W * SRAM_H * 1.7
    side = max(math.sqrt(area), SRAM_W + 4 * HALO)
    return int(math.ceil(side / 10.0) * 10)


def pad_groups(cols, rows, layout, rng):
    """Return {side: [pad names]} for the chosen pad layout."""
    ctl = ["addr", "ctl", "en"] + (["addr_hi"] if rows > 1 else [])
    din = [f"din{c}{h}" for c in range(cols) for h in "lh"]
    dout = [f"dout{c}{h}" for c in range(cols) for h in "lh"]
    groups = {s: [] for s in SIDES}
    if layout == "south":
        groups["S"] = din[:2] + ctl + din[2:] + dout
    elif layout == "split":
        groups["W"], groups["S"], groups["N"] = ctl, din, dout
    elif layout == "lanes":
        groups["W"] = list(ctl)
        for c in range(cols):
            side = SIDES[c % 4]
            groups[side] += [f"din{c}l", f"din{c}h", f"dout{c}l", f"dout{c}h"]
    elif layout == "random":
        for p in ctl + din + dout:
            groups[rng.choice(SIDES)].append(p)
    else:
        raise SystemExit(f"unknown pad layout {layout}")
    return groups


def pad_lines(groups, side):
    out = []
    for s, names in groups.items():
        n = len(names)
        for i, name in enumerate(names):
            t = round(side * (i + 1) / (n + 1))
            x, y = {"S": (t, 0), "N": (t, side),
                    "W": (0, t), "E": (side, t)}[s]
            out.append(f".pad {name} {x} {y}")
    return out


def macro_lines(cols, rows):
    out = []
    for c in range(cols):
        for r in range(rows):
            m = f"m{c}_{r}"
            out.append(f".macro {m} {SRAM_W} {SRAM_H} X Y")
            out += [f".pin {m} {p} {x} 0" for p, x in SRAM_PINS]
    if rows > 1:
        h = 12 * (rows + 1)
        out.append(f".macro dec 30 {h} X Y R90")
        out.append(f".pin dec a 0 {h // 3}")
        out.append(f".pin dec g 0 {2 * h // 3}")
        out += [f".pin dec e{r} 30 {12 * (r + 1)}" for r in range(rows)]
        w = 24 * (rows + 1)
        for c in range(cols):
            mx = f"mux{c}"
            out.append(f".macro {mx} {w} 30 X Y R90")
            out += [f".pin {mx} in{r} {24 * (r + 1)} 0" for r in range(rows)]
            out.append(f".pin {mx} sel 0 15")
            out.append(f".pin {mx} ol {w // 3} 30")
            out.append(f".pin {mx} oh {2 * w // 3} 30")
    return out


def net_lines(cols, rows):
    srams = [f"m{c}_{r}" for c in range(cols) for r in range(rows)]
    out = [".net addr 10 addr " + " ".join(f"{m}.ad" for m in srams),
           ".net ctl 2 ctl " + " ".join(f"{m}.ctl" for m in srams)]
    if rows == 1:
        out.append(".net en 1 en " + " ".join(f"{m}.en" for m in srams))
    else:
        muxes = " ".join(f"mux{c}.sel" for c in range(cols))
        out.append(f".net addr_hi 2 addr_hi dec.a {muxes}")
        out.append(".net en 1 en dec.g")
        for r in range(rows):
            ens = " ".join(f"m{c}_{r}.en" for c in range(cols))
            out.append(f".net en{r} 1 dec.e{r} {ens}")
    for c in range(cols):
        for h in "lh":
            lane = " ".join(f"m{c}_{r}.di_{h}" for r in range(rows))
            out.append(f".net din{c}{h} 16 din{c}{h} {lane}")
            if rows == 1:
                out.append(f".net dout{c}{h} 16 m{c}_0.do_{h} dout{c}{h}")
            else:
                for r in range(rows):
                    out.append(f".net rd{c}_{r}{h} 16 m{c}_{r}.do_{h} mux{c}.in{r}")
                out.append(f".net dout{c}{h} 16 mux{c}.o{h} dout{c}{h}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cols", type=int)
    ap.add_argument("rows", type=int)
    ap.add_argument("--pads", default="split",
                    choices=["south", "split", "lanes", "random"])
    ap.add_argument("--blockage", action="store_true",
                    help="block the top-right corner (like d4.fp)")
    ap.add_argument("--fixed", action="store_true",
                    help="pre-place m0_0 at the lower-left corner")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = random.Random(a.seed)

    side = core_side(a.cols, a.rows)
    lines = [f"# generated: {a.cols} x {a.rows} array of CF_SRAM_1024x32, "
             f"pads={a.pads}, seed={a.seed}",
             f".core {side} {side}", f".halo {HALO}"]
    lines += pad_lines(pad_groups(a.cols, a.rows, a.pads, rng), side)
    lines += macro_lines(a.cols, a.rows)
    if a.fixed:
        lines.append(".fixed m0_0 0 0 N")
    if a.blockage:
        bw, bh = side // 5, side // 6
        lines.append(f".blockage {side - bw} {side - bh} {bw} {bh}")
    lines += net_lines(a.cols, a.rows)
    print("\n".join(lines))


if __name__ == "__main__":
    main()