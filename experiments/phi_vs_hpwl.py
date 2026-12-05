"""Report 3 

Phi  = sum over clique edges of weight * squared distance, at macro CENTRES
       (what quad minimizes)
HPWL = sum over nets of weight * half-perimeter, at PINS (what is graded)

"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from macroplace import floorplan, quad, seed, pack, anneal, evaluate 


def centres(fp, pl):
    out = {}
    for m in fp.movable:
        X, Y, o = pl[m]
        w, h = fp.macros[m].size(o)
        out[m] = (X + w / 2, Y + h / 2)
    return out


def at_points(fp, pts, orient):
    """Each macro centred on its quadratic point."""
    pl = dict(fp.fixed)
    for m, (cx, cy) in pts.items():
        w, h = fp.macros[m].size(orient[m])
        pl[m] = (round(cx - w / 2), round(cy - h / 2), orient[m])
    return pl


def net_phi(fp, pos, net):
    objs = quad.objects_of(fp, net)
    k = len(objs)
    if k < 2:
        return 0.0
    P = [pos[o] if o in pos else quad.anchor_pos(fp, o) for o in objs]
    w = net.weight / (k - 1)
    return sum(w * ((P[i][0] - P[j][0]) ** 2 + (P[i][1] - P[j][1]) ** 2)
               for i in range(k) for j in range(i + 1, k))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("fp")
    ap.add_argument("--placement")
    ap.add_argument("--budget", type=float, default=20.0)
    ap.add_argument("--out", default=os.path.join(ROOT, "experiments", "results"))
    a = ap.parse_args()
    fp = floorplan.parse(a.fp)
    name = os.path.splitext(os.path.basename(a.fp))[0]

    # the printed points, as `run.py quad` then `run.py seed` see them
    pts = {m: (float(x), float(y)) for m, x, y in
           (l.split() for l in quad.format_points(quad.quadratic_place(fp)).splitlines())}
    gp, gn, orient = seed.make_seed(fp, pts)
    packed = dict(fp.fixed)
    packed.update(pack.pack_floorplan(fp, gp, gn, orient))
    if a.placement:
        final, _ = floorplan.read_placement(a.placement)
    else:
        final = anneal.place(fp, budget=a.budget)

    cases = [("Quadratic points (overlapping, not legal)", pts, at_points(fp, pts, orient)),
             ("Packed seed", centres(fp, packed), packed),
             ("Annealed (final)", centres(fp, final), final)]
    L = [f"# Report 3: where Phi and HPWL disagree, on {name}", "",
         "## 1. The same placements under both measures", "",
         "| Placement | Phi (centres) | HPWL (pins) | Legal |", "|---|---:|---:|---|"]
    for label, pos, pl in cases:
        L.append(f"| {label} | {quad.phi(fp, pos):,.0f} | {evaluate.hpwl(fp, pl):,} | "
                 f"{'yes' if evaluate.check_legal(fp, pl)[0] else 'no'} |")
    L += ["", "The quadratic points have the smallest Phi by construction, but they overlap. "
          "The legal annealed placement has a much larger Phi than the points, and the "
          "packed seed has a larger Phi and HPWL than both: Phi and HPWL agree that "
          "annealing improves on the packed seed, but they rank the illegal points "
          "and the legal result very differently.", ""]

    # 2. Orientation: Phi cannot see it, HPWL can.
    m = max((mm for mm in fp.movable if len(fp.macros[mm].orients) > 1),
            key=lambda mm: fp.macros[mm].w * fp.macros[mm].h)
    X, Y, _ = final[m]
    L += [f"## 2. Orientation: {m} kept at ({X}, {Y}) in the final placement, "
          "only its orientation changed", "",
          "| Orientation | Phi | HPWL |", "|---|---:|---:|"]
    for o in fp.macros[m].orients:
        if fp.macros[m].size(o) != fp.macros[m].size(final[m][2]):
            continue           
        trial = dict(final)
        trial[m] = (X, Y, o)
        L.append(f"| {o}{' (final)' if o == final[m][2] else ''} | "
                 f"{quad.phi(fp, centres(fp, trial)):,.0f} | {evaluate.hpwl(fp, trial):,} |")
    L += ["", "Phi uses the macro centre, which does not move when the macro is "
          "flipped, so every orientation has the same Phi. HPWL uses the pins, "
          "which are all on one edge of an SRAM, so it changes.", ""]

    # 3. Per net: squared against linear, clique against bounding box.
    pos = centres(fp, final)
    tp = quad.phi(fp, pos)
    th = evaluate.hpwl(fp, final)
    rows = []
    for net in fp.nets:
        p = net_phi(fp, pos, net) / tp
        h = evaluate.net_hpwl(fp, final, net) / th
        rows.append((abs(p - h), net.name, net.weight,
                     len(quad.objects_of(fp, net)), p, h))
    rows.sort(reverse=True)
    L += ["## 3. Nets whose share of Phi and of HPWL differ most (final placement)", "",
          "| Net | Weight | Objects | Share of Phi | Share of HPWL |",
          "|---|---:|---:|---:|---:|"]
    for _, n, w, k, p, h in rows[:6]:
        L.append(f"| {n} | {w} | {k} | {100 * p:.1f} % | {100 * h:.1f} % |")
    L += ["", "Phi squares distances, so one long connection dominates it; HPWL grows "
          "linearly. Phi also adds every pair of a k-object net (the clique), "
          "while HPWL only counts the bounding box, so wide nets such as the "
          "address bus weigh differently in the two measures."]

    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"phi_vs_hpwl_{name}.md")
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()