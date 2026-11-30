# Edge cases for quad/seed: fixed macro on a net (anchor), a macro with no nets,
# a macro listed twice in one net, and the none / Y X / R90 X Y symmetry sets.
.core 1000 1000
.halo 10
.pad p1 0 500
.pad p2 1000 500
.macro a 100 50 R90 X Y
.pin a x 0 10
.pin a y 100 40
.macro b 100 50 none
.pin b x 10 0
.macro c 100 50 Y X
.pin c x 50 50
.macro f 100 100 none
.pin f q 50 0
.macro lonely 40 40 R90
.fixed f 800 800 N
.net n1 8 a.y b.x c.x f.q
.net n2 2 p2 c.x c.x a.x
.net early 4 p1 a.x
