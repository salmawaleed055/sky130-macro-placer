"""Unit tests for the seed tie rules.
    python3 -m unittest discover -s tests_own -v
"""
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from macroplace import floorplan, quad, seed  # noqa: E402

ORDER = ["N", "S", "W", "E", "FN", "FS", "FW", "FE"]


def generated(cols, rows, pads):
    """Write a generated floorplan to a temp file and parse it"""
    text = subprocess.run(
        [sys.executable, os.path.join(ROOT, "experiments", "gen_fp.py"),
         str(cols), str(rows), "--pads", pads],
        check=True, capture_output=True, text=True).stdout
    f = tempfile.NamedTemporaryFile("w", suffix=".fp", delete=False)
    f.write(text)
    f.close()
    fp = floorplan.parse(f.name)
    os.unlink(f.name)
    return fp


def expected_orient(costs):
    """costs within 1e-6 of the minimum are equal,
    and the first one in N, S, W, E, FN, FS, FW, FE wins."""
    low = min(costs.values())
    return next(o for o in ORDER if o in costs and costs[o] < low + 1e-6)


class SequencePairTies(unittest.TestCase):
    def test_equal_keys_sorted_by_name(self):
        # b and a have the same x - y and the same x + y: name decides.
        pts = {"b": (5.0, 1.0), "a": (5.0, 1.0), "c": (0.0, 0.0)}
        gp, gn = seed.sequence_pair(pts, ["b", "a", "c"])
        self.assertEqual(gp, ["c", "a", "b"])
        self.assertEqual(gn, ["c", "a", "b"])

    def test_gp_by_x_minus_y_gn_by_x_plus_y(self):
        # p is top-left of q: p comes first in GP (smaller x - y)
        # but q comes first in GN (smaller x + y) -> p is above q.
        pts = {"p": (0.0, 10.0), "q": (5.0, 0.0)}
        gp, gn = seed.sequence_pair(pts, ["p", "q"])
        self.assertEqual(gp, ["p", "q"])
        self.assertEqual(gn, ["q", "p"])


class OrientationTies(unittest.TestCase):
    def pick(self, costs):
        """Run choose_orients' rule on a hand-made cost table."""
        best, best_o = None, None
        for o in [o for o in ORDER if o in costs]:
            c = costs[o]
            if best is None or c < best - seed.TIE:
                best, best_o = c, o
        return best_o

    def test_tolerance_constant(self):
        self.assertEqual(seed.TIE, 1e-6)

    def test_exact_tie_takes_earlier(self):
        self.assertEqual(self.pick({"N": 5.0, "FN": 5.0}), "N")
        self.assertEqual(self.pick({"W": 3.0, "FS": 3.0, "N": 4.0}), "W")

    def test_tiny_difference_counts_as_tie(self):
        # FN is cheaper by 1e-7 < 1e-6: still a tie, N wins.
        self.assertEqual(self.pick({"N": 5.0, "FN": 5.0 - 1e-7}), "N")

    def test_real_difference_wins(self):
        # FN is cheaper by 1e-5 > 1e-6: FN wins.
        self.assertEqual(self.pick({"N": 5.0, "FN": 5.0 - 1e-5}), "FN")


class GeneratedArrays(unittest.TestCase):
    def check(self, fp):
        # Round-trip through the printed format, exactly as the grader does:
        # quad prints 4 decimals, and seed reads those printed numbers.
        raw = quad.quadratic_place(fp)
        pts = {m: (float(quad.fmt(x)), float(quad.fmt(y)))
               for m, (x, y) in raw.items()}
        gp, gn, ori = seed.make_seed(fp, pts)
        # Every movable macro appears once in GP, GN and ORIENT.
        self.assertEqual(sorted(gp), fp.movable)
        self.assertEqual(sorted(gn), fp.movable)
        self.assertEqual(sorted(ori), fp.movable)
        # GP and GN are sorted by (key, name).
        for seq, key in ((gp, lambda m: pts[m][0] - pts[m][1]),
                         (gn, lambda m: pts[m][0] + pts[m][1])):
            self.assertEqual(seq, sorted(fp.movable, key=lambda m: (key(m), m)))
        # Each orientation is allowed and follows the tie rule.
        tg = seed.pin_targets(fp, pts)
        for m in fp.movable:
            costs = {o: seed.orient_cost(fp, m, o, pts[m], tg[m])
                     for o in fp.macros[m].orients}
            self.assertIn(ori[m], fp.macros[m].orients)
            self.assertEqual(ori[m], expected_orient(costs), m)
        return pts, ori

    def test_2x2_split(self):
        self.check(generated(2, 2, "split"))

    def test_4x4_lanes(self):
        pts, ori = self.check(generated(4, 4, "lanes"))
        # The four banks of a lane share one point, so the name breaks the tie.
        self.assertEqual(pts["m0_0"], pts["m0_3"])
        # m1_2 costs the same in N, S, FN and FS: N is first.
        self.assertEqual(ori["m1_2"], "N")
        # dec costs the same in W and FS: W comes first.
        self.assertEqual(ori["dec"], "W")

    def test_4x4_south(self):
        self.check(generated(4, 4, "south"))


if __name__ == "__main__":
    unittest.main()