import sys

from macroplace import floorplan

USAGE = """usage:
    python3 run.py quad FP
    python3 run.py seed FP POINTS
    python3 run.py pack FP SPFILE
    python3 run.py eval FP PLACEMENT
    python3 run.py draw FP PLACEMENT
    python3 run.py place FP
"""

def cmd_quad(fp_path):
    from macroplace import quad
    fp = floorplan.parse(fp_path)
    return quad.format_points(quad.quadratic_place(fp))


def cmd_seed(fp_path, pts_path):
    from macroplace import quad, seed
    fp = floorplan.parse(fp_path)
    return seed.format_seed(*seed.make_seed(fp, quad.read_points(pts_path)))

def cmd_pack(fp_path, sp_path):
    from macroplace import pack
    fp = floorplan.parse(fp_path)
    gp, gn, orient = pack.read_sp(sp_path)
    return floorplan.format_placement(pack.pack_floorplan(fp, gp, gn, orient))


def cmd_eval(fp_path, pl_path):
    from macroplace import evaluate
    fp = floorplan.parse(fp_path)
    pl, problems = floorplan.read_placement(pl_path)
    known = {m: v for m, v in pl.items()
             if m in fp.macros and v[2] in fp.macros[m].pin_off}
    h = evaluate.hpwl(fp, known)
    legal, _ = evaluate.check_legal(fp, pl)
    return f"HPWL {h}\n{'LEGAL' if legal and not problems else 'ILLEGAL'}"


def cmd_draw(fp_path, pl_path):
    from macroplace import draw
    fp = floorplan.parse(fp_path)
    pl, _ = floorplan.read_placement(pl_path)
    return draw.svg(fp, pl)


def cmd_place(fp_path):
    from macroplace import anneal
    fp = floorplan.parse(fp_path)
    return floorplan.format_placement(anneal.place(fp))


COMMANDS = {"quad": (cmd_quad, 1), "seed": (cmd_seed, 2),
            "pack": (cmd_pack, 2), "eval": (cmd_eval, 2)}
COMMANDS["draw"] = (cmd_draw, 2)
COMMANDS["place"] = (cmd_place, 1)


def main(argv):
    if len(argv) < 2 or argv[1] not in COMMANDS or len(argv) - 2 != COMMANDS[argv[1]][1]:
        sys.stderr.write(USAGE)
        return 2
    fn, _ = COMMANDS[argv[1]]
    sys.stdout.write(fn(*argv[2:]) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
