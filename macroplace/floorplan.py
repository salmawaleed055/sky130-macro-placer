ORIENTS = ["N", "S", "W", "E", "FN", "FS", "FW", "FE"]
ROTATED = {"W", "E", "FW", "FE"}


def allowed_orients(symmetry):
    s = set(symmetry)
    if s <= {"none"}:
        ok = {"N"}
    elif "R90" in s:
        ok = set(ORIENTS) if ("X" in s or "Y" in s) else {"N", "S", "W", "E"}
    elif s == {"X"}:
        ok = {"N", "FS"}
    elif s == {"Y"}:
        ok = {"N", "FN"}
    elif s == {"X", "Y"}:
        ok = {"N", "S", "FN", "FS"}
    else:
        raise ValueError(f"unknown symmetry {symmetry}")
    return [o for o in ORIENTS if o in ok]


def oriented_size(w, h, o):
    return (h, w) if o in ROTATED else (w, h)


def xform(x, y, w, h, o):
    if o == "N":
        return x, y
    if o == "S":
        return w - x, h - y
    if o == "W":
        return h - y, x
    if o == "E":
        return y, w - x
    if o == "FN":
        return w - x, y
    if o == "FS":
        return x, h - y
    if o == "FW":
        return y, x
    if o == "FE":
        return h - y, w - x
    raise ValueError(f"bad orientation {o}")


def tokens(path):
    with open(path) as f:
        for raw in f:
            t = raw.split("#", 1)[0].split()
            if t:
                yield t


class Macro:
    def __init__(self, name, w, h, symmetry):
        self.name = name
        self.w = w
        self.h = h
        self.orients = allowed_orients(symmetry)
        self.pins = {}
        self.pin_off = {}

    def size(self, o):
        return oriented_size(self.w, self.h, o)


class Net:
    def __init__(self, name, weight, terms):
        self.name = name
        self.weight = weight
        self.terms = terms


class Floorplan:
    def __init__(self):
        self.W = self.H = 0
        self.halo = 0
        self.pads = {}
        self.macros = {}
        self.fixed = {}
        self.blockages = []
        self.nets = []
        self.movable = []

    def fixed_box(self, name):
        X, Y, o = self.fixed[name]
        w, h = self.macros[name].size(o)
        return (X, Y, w, h)


ORDER = {".core": 0, ".halo": 0, ".pad": 0, ".macro": 0, ".pin": 1, ".fixed": 1, ".blockage": 1, ".net": 1}


def parse(path):
    fp = Floorplan()
    for t in sorted(tokens(path), key=lambda t: ORDER.get(t[0], 2)):
        k = t[0]
        if k == ".core":
            fp.W, fp.H = int(t[1]), int(t[2])
        elif k == ".halo":
            fp.halo = int(t[1])
        elif k == ".pad":
            fp.pads[t[1]] = (int(t[2]), int(t[3]))
        elif k == ".macro":
            fp.macros[t[1]] = Macro(t[1], int(t[2]), int(t[3]), t[4:])
        elif k == ".pin":
            fp.macros[t[1]].pins[t[2]] = (int(t[3]), int(t[4]))
        elif k == ".fixed":
            fp.fixed[t[1]] = (int(t[2]), int(t[3]), t[4])
        elif k == ".blockage":
            fp.blockages.append(tuple(int(v) for v in t[1:5]))
        elif k == ".net":
            terms = []
            for term in t[3:]:
                if term in fp.pads:
                    terms.append((None, term))
                else:
                    m, pin = term.split(".", 1)
                    terms.append((m, pin))
            fp.nets.append(Net(t[1], int(t[2]), terms))
        else:
            raise ValueError(f"unknown keyword {k}")
    for m in fp.macros.values():
        for o in ORIENTS:
            m.pin_off[o] = {p: xform(x, y, m.w, m.h, o) for p, (x, y) in m.pins.items()}
    fp.movable = sorted(m for m in fp.macros if m not in fp.fixed)
    return fp


def read_placement(path):
    pl, problems = {}, []
    for t in tokens(path):
        if len(t) != 4:
            problems.append("bad line " + " ".join(t))
            continue
        try:
            pl_val = (int(t[1]), int(t[2]), t[3])
        except ValueError:
            problems.append("non-integer coordinate on " + t[0])
            continue
        if t[0] in pl:
            problems.append("repeated macro " + t[0])
        pl[t[0]] = pl_val
    return pl, problems


def format_placement(pl):
    return "\n".join(f"{m} {X} {Y} {o}" for m, (X, Y, o) in sorted(pl.items()))
