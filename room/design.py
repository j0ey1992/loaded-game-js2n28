"""The night garden: a glasshouse with arched windows, a full moon on the left, a stained-glass firefly on the right.
Beside every lamp lies a tile with that lamp's own flower."""
from kit import *
from parts import *
import kit

HEIGHT = 5.1
UP = LEVEL


def shine(name, gain=1.0):
    """Light that carries its own colours, for the sky and the glass."""
    if name in kit.M: return kit.M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    a = n.new('ShaderNodeAttribute'); a.attribute_name = 'Col'; e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial')
    e.inputs[1].default_value = gain
    m.node_tree.links.new(a.outputs['Color'], e.inputs[0]); m.node_tree.links.new(e.outputs[0], o.inputs[0]); kit.M[name] = m
    return m


class Wall:
    """Draw on a wall: u runs along it, z up, out is how far it stands into the room."""
    def __init__(s, left): s.left = left
    def cut(s, P, h, u, z, out, m, edge=.015, **k):
        if s.left: return extrude([(-a, b) for a, b in P][::-1], h, -.72 + out, -u, z, m, edge, rx=pi / 2, rz=pi / 2, **k)
        return extrude(P, h, u, .72 - out, z, m, edge, rx=pi / 2, **k)
    def bar(s, u0, u1, z0, z1, out0, out1, m, r=.015):
        if s.left: return bx(-.72 + out0, -.72 + out1, u0, u1, z0, z1, m, r)
        return bx(u0, u1, -.72 + out0, -.72 + out1, z0, z1, m, r)
    def at(s, u, z, out): return (-.72 + out, -u, z) if s.left else (u, .72 - out, z)
    def line(s, P, r, m, out, **k): return tube([s.at(u, z, out) for u, z in P], r, m, res=4, **k)


def arc(r, z, n=24, a0=pi, a1=0.): return [(r * math.cos(a0 + (a1 - a0) * i / n), z + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def petalshape(L, W, n=14):
    up = [(L * i / n, W / 2 * math.sin(pi * (i / n) ** .8)) for i in range(n + 1)]
    return [(x, -y) for x, y in up] + [(x, y) for x, y in up[::-1]][1:-1]


def flowertile(x, y, z, c0, c1, n):
    bx(x - .47, x + .47, y - .47, y + .47, z - .02, z + .012, mat('tilebed', '#152f3a', .2, coat=.8), .01, seg=2)
    ringline(outline(.84, .84, .08), .012, mat('tilebrass', '#c4934a', .3, metal=.9), x, -y, z + .014)
    P = petalshape(.33, .30 if n < 7 else .2)
    for k in range(n):
        extrude(P, .014, x, -y, z + .01 + .004 * k / n, mat('fl' + (c0 if k % 2 else c1), c0 if k % 2 else c1, .2, coat=.9), .004, rz=k * 2 * pi / n + .3)
    disc(.085, .03, x, -y, z + .012, mat('tileeye', '#ffcf5a', .3, coat=.6), .01, 32)


def vine(w, u, z0, z1, q, sway=.16, dens=17):
    P = [(u + sway * math.sin(i * .9 + u), z0 + (z1 - z0) * i / 14) for i in range(15)]
    w.line(P, .022, mat('stem', '#4a5a2a', .6), .34)
    V, F, C = [], [], []
    for i in range(int((z1 - z0) * dens)):
        t = q.random(); a, z = P[min(14, int(t * 14.99))]; p = w.at(a + q.uniform(-.2, .2), z + q.uniform(-.1, .1), .36 + q.uniform(0, .1))
        c = q.choice((('#0f4a34', '#2f9a57'), ('#0d3f33', '#1f8054'), ('#1b5a2e', '#5cb551')))
        face = 0 if w.left else -pi / 2
        oval(V, F, C, p, face + q.uniform(-1.1, 1.1), q.uniform(-.9, .1), q.uniform(.24, .36), q.uniform(.17, .23), c[0], c[1], droop=.3)
    coloured(V, F, C, mat('leaf', rough=.4, attr=True, coat=.4))


def make():
    q = random.Random(11)
    slate = [mat('slate%d' % i, c, .34, kind='stone', coat=.35) for i, c in enumerate(('#3c5a68', '#34505f', '#456573'))]
    moss = mat('moss', '#1c3a30', .95)
    terra = [mat('terra%d' % i, c, .5, kind='stone', coat=.15) for i, c in enumerate(('#a2583f', '#94503c', '#ad6547'))]
    brick = mat('brick', '#6d3a34', .7, bump=.3, scale=40)
    copper = mat('copper', '#c4854a', .28, metal=.9)
    iron = mat('iron', '#1d5a50', .35, coat=.6)
    plaster = mat('plaster', '#1f4a52', .75, bump=.2, scale=26, vary=.08)
    glaze = [mat('glaze%d' % i, c, .15, coat=1) for i, c in enumerate(('#1c6a66', '#175a5c', '#247a70'))]
    dark = mat('dark', '#10222b', .6)
    wood = mat('wood', '#5b3626', .4, kind='wood', coat=.3)

    # Floor: worn slate below, a terracotta terrace along the walls, copper on the step.
    ring = {}
    for x, y, z in floors():
        high = z > .1
        bx(x - .5, x + .5, y - .5, y + .5, -.42, z - .02, brick if high else moss, 0)
        if high:
            for a in (0, 1):
                for b in (0, 1):
                    k = (int(x) * 2 + a + int(y) * 2 + b) % 2
                    u0, v0 = x - .5 + a * .5, y - .5 + b * .5
                    bx(u0 + .008, u0 + .492, v0 + .008, v0 + .492, z - .05, z, terra[q.randrange(3)], .012, seg=2)
        else:
            m = slate[q.randrange(3)]
            if q.random() < .3:
                bx(x - .488, x - .01, y - .488, y + .488, z - .05, z, m, .014, seg=2); bx(x + .01, x + .488, y - .488, y + .488, z - .05, z, slate[q.randrange(3)], .014, seg=2)
            else: bx(x - .488, x + .488, y - .488, y + .488, z - .05, z, m, .014, seg=2)
    W1, D1 = W - .5, D - .5
    # The step: small glazed bricks under a rounded copper nose.
    for k in range(int((D1 - 1.5) / .3)):
        for r in range(2): bx(1.5, 1.525, 1.5 + k * .3 + .01, 1.5 + k * .3 + .29, .06 + r * .34, .38 + r * .34, glaze[q.randrange(3)], .012, seg=2)
    for k in range(int((W1 - 1.5) / .3)):
        for r in range(2): bx(1.5 + k * .3 + .01, 1.5 + k * .3 + .29, 1.5, 1.525, .06 + r * .34, .38 + r * .34, glaze[q.randrange(3)], .012, seg=2)
    bx(1.38, 1.56, 1.38, D1, UP - .055, UP + .012, copper, .025); bx(1.38, W1, 1.38, 1.56, UP - .058, UP + .009, copper, .025)

    # A ring of inlay round the great flower: copper lines and moons in every phase.
    for r in (1.72, 2.32): loop(r + .28, .004, copper, .014, 5, -5)
    pale = mat('inlay', '#cfe0dc', .2, coat=.9); shade = mat('inlay2', '#1a3543', .3, coat=.6)
    for k in range(16):
        a = k * pi / 8 + pi / 16; x, y = 5 + 2.30 * math.cos(a), -5 + 2.30 * math.sin(a)
        disc(.135, .012, x, y, 0, pale, .004, 40)
        if k % 4: disc(.125, .008, x + (.05 * (k % 4) - .02) * -math.sin(a), y + (.05 * (k % 4) - .02) * math.cos(a), .008, shade, .003, 40)

    for x, y, c0, c1, n in ((1, 9, '#ff6f91', '#e0446f', 8), (1, 4, '#7f8cff', '#5560e0', 6), (0, 1, '#ffffff', '#cfdcf5', 6), (5, 1, '#ffb02e', '#ff8a1f', 10),
                            (10, 1, '#b57bff', '#8b4be0', 5), (9, 5, '#ff5a3c', '#d93a2a', 4), (7, 8, '#8fe06a', '#4fb04a', 7), (3, 9, '#4fc3ff', '#2a93e0', 5)):
        flowertile(x, y, UP if x < 2 or y < 2 else 0, c0, c1, n)

    top = HEIGHT - .35; sill = 1.95; spring = 3.25; ww = 1.22
    for w in (Wall(True), Wall(False)):
        end = D1 if w.left else W1
        # The night outside, one picture behind all windows.
        V, F, C = [], [], []; nu, nz = 60, 24
        lo, mid, hi = lin('#3f7fa6')[:3], lin('#234a86')[:3], lin('#141d4f')[:3]
        for j in range(nz + 1):
            for i in range(nu + 1):
                t = j / nz; u = -.8 + (end + .8) * i / nu; z = sill - .2 + (top - sill + .2) * t
                c = [a + (b - a) * t * 2 for a, b in zip(lo, mid)] if t < .5 else [a + (b - a) * (t * 2 - 1) for a, b in zip(mid, hi)]
                if w.left:
                    d = math.hypot(u - 5, z - 3.35); g = .55 * math.exp(-d * d / 1.3); c = [v + g * k for v, k in zip(c, (.8, .85, .75))]
                V.append(w.at(u, z, .01)); C.append((*c, 1))
        for j in range(nz):
            for i in range(nu): a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1) if not w.left else (a, a + nu + 1, a + nu + 2, a + 1))
        coloured(V, F, C, shine('skylight', .95), smooth=False)
        star = mat('star', '#eaf4ff', emit=1.4)
        for i in range(70):
            u, z = q.uniform(0, end), q.uniform(3, top - .3)
            if not (w.left and abs(u - 5) < 1.1): ball(q.choice((.011, .016, .024)), *w.at(u, z, .02), star)
        for k, (c, base, amp) in enumerate((('#2c5f80', 2.75, .28), ('#17405a', 2.42, .22), ('#0b2836', 2.12, .16))):
            P = [(-.7, sill - .2), (end, sill - .2)] + [(u, base + amp * math.sin(u * (1.1 + k * .5) + k * 2 + w.left) + amp * .4 * math.sin(u * 3.1 + k)) for u in np.linspace(end, -.7, 70)]
            w.cut(P, .01, 0, 0, .03 + k * .012, mat('hill%d' % k, c, emit=.52), 0)
        for i in range(9):  # tall dark trees
            u = q.uniform(0, end); h = q.uniform(.7, 1.15)
            w.cut([(-.17, 0), (.17, 0), (.10, h * .45), (.06, h * .8), (0, h), (-.06, h * .8), (-.10, h * .45)], .01, u, sill - .1, .065, mat('tree', '#08202c', emit=.5), 0)

        mids = [1.55, 5.0, 8.45]
        # The wall itself: glazed bricks, plaster, and an arch over every window.
        w.bar(-.95, end, -.42, UP + .02, -.23, .02, dark, 0); w.bar(-.95, end, UP, sill, -.23, .10, dark, 0)
        row = 0; z = UP + .04
        while z < sill - .12:
            u = -.62 - (row % 2) * .2
            while u < end - .02:
                a, b = max(u, -.62) + .008, min(u + .4, end) - .008
                if b - a > .04: w.bar(a, b, z, z + .185, .08, .145, glaze[q.randrange(3)], .014)
                u += .4
            z += .2; row += 1
        edges = [-.62] + [e for m_ in mids for e in (m_ - ww, m_ + ww)] + [end]
        for i in range(0, len(edges), 2): w.bar(edges[i], edges[i + 1], sill - .05, top, .06, .17, plaster, .01)
        for n_, u in enumerate(mids):
            w.cut(arc(ww, spring) + [(ww, top), (-ww, top)], .11, u, 0, .06, plaster, .01)
            # Frame, ribs and rays.
            A = [(u - ww + .04, sill)] + [(u + a, b) for a, b in arc(ww - .04, spring)] + [(u + ww - .04, sill)]
            w.line(A, .055, iron, .2); w.line([(a + (.06 if a < u else -.06), b) for a, b in A], .018, copper, .235)
            w.bar(u - ww, u + ww, spring - .035, spring + .035, .12, .2, iron)
            if w.left or n_ != 1:
                w.bar(u - .035, u + .035, sill, spring, .12, .2, iron)
                for s in (-1, 1): w.bar(u + s * ww * .5 - .02, u + s * ww * .5 + .02, sill, spring, .12, .18, iron)
                w.bar(u - ww, u + ww, sill + .62, sill + .66, .12, .18, iron)
                for a in (pi * .25, pi * .5, pi * .75): w.line([(u + .34 * math.cos(a), spring + .34 * math.sin(a)), (u + (ww - .05) * math.cos(a), spring + (ww - .05) * math.sin(a))], .024, iron, .16)
                w.line([(u + a, b) for a, b in arc(.34, spring)], .026, iron, .16)
            # A deep wooden sill.
            w.bar(u - ww - .14, u + ww + .14, sill - .11, sill + .01, .08, .42, wood, .03)
        if w.left:
            m = w.cut([(1.0 * math.cos(a), 1.0 * math.sin(a)) for a in np.linspace(0, 2 * pi, 65)[:-1]], .006, 5.0, 3.35, .024, mat('moon', '#fff3cf', emit=1.05), 0)
            for a, b, r in ((-.3, .35, .2), (.35, .1, .26), (-.1, -.35, .17), (-.55, -.05, .12), (.2, .6, .1)):
                w.cut([(r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * pi, 33)[:-1]], .004, 5.0 + a, 3.35 + b, .031, mat('crater', '#e9d6a4', emit=.95), 0)
        else:
            glass(w, 5.0, 3.05)

        # Cornice, skirting, and a string of little bulbs hung from pier to pier.
        w.bar(-.95, end + .04, top, top + .3, -.26, .30, iron, .04); w.bar(-.9, end + .02, top - .07, top, .1, .24, copper, .02)
        w.bar(-.6, end, UP, UP + .13, .1, .22, wood, .02)
        hooks = [-.05, 3.28, 6.72, end - .15]
        for a, b in zip(hooks, hooks[1:]):
            P = [(a + (b - a) * t, top - .1 - 1.1 * t * (1 - t)) for t in np.linspace(0, 1, 25)]
            w.line(P, .011, dark, .36)
            for i, (u, z) in enumerate(P[2:-1:3]): ball(.05, *w.at(u, z - .055, .36), mat('bulb%d' % (i % 2), ('#ffc766', '#ffe7ae')[i % 2], emit=1.5))
        for u in (3.28, 6.72): vine(w, u, UP + .3, top - .5, q)
    vine(Wall(True), D1 - .35, UP + .3, 3.9, q); vine(Wall(False), W1 - .35, UP + .3, 3.7, q)
    vine(Wall(True), .02, 2.0, top - .3, q, .1); vine(Wall(False), .1, 2.0, top - .3, q, .1)
    bx(-.8, -.42, -.8, -.42, UP, top, iron, .05); bx(-1.0, -.4, -1.0, -.4, top - .01, top + .315, iron, .02)
    bx(-.97, -.545, D1 - .01, D1 + .035, UP - .1, top, iron, .01); bx(W1 - .01, W1 + .035, -.97, -.545, UP - .1, top, iron, .01)

    # Moonlight falls in from the left; the lamps of the game bring the warmth.
    sky('#a5b8e8', .5)
    area((W * .4, D + 6, 11), (W * .5, D * .4, 0), 9, 6, 1050, '#b9ccff'); area((W + 6, D * .4, 10), (W * .3, D * .4, 0), 8, 6, 760, '#ffd9b8'); area((5, 5, 13), (5, 5, 0), 9, 9, 330, '#dfe8ff')
    area((.1, 5, 4.2), (5, 6, 0), 2.4, 2.2, 190, '#cfe0ff')
    for u in (1.6, 5, 8.4): lamp(u, .3, 4.0, 9); lamp(.3, u, 4.0, 9)


def glass(w, u, z):
    """The window everybody remembers: a firefly in coloured glass."""
    lead = mat('lead', '#0d1a22', .5)
    def piece(P, c, x, y, rot=0, out=.075, e=.85, rim=.016):
        co, si = math.cos(rot), math.sin(rot); Q = [(x + a * co - b * si, y + a * si + b * co) for a, b in P]
        w.cut(Q, .02, u, z, out, mat('g' + c, c, emit=e), 0); w.line([(u + a, z + b) for a, b in Q + Q[:1]], rim, lead, out + .025)
    # Rays behind it.
    for k in range(20):
        a0, a1 = k * pi / 10, (k + 1) * pi / 10; c = ('#1c5f8c', '#2a7f97', '#174a7c')[k % 3]
        def reach(a):
            r = 0
            while True:
                r += .03; x, y = r * math.cos(a), r * math.sin(a); zz = z + y
                if abs(x) > 1.2 or zz < 1.96 or (zz > 3.25 and math.hypot(x, zz - 3.25) > 1.2): return r
        P = [(0, 0)] + [(reach(a) * math.cos(a), reach(a) * math.sin(a)) for a in np.linspace(a0, a1, 5)]
        piece(P, c, 0, 0, 0, .05, .62, .012)
    for s in (-1, 1):
        piece(petalshape(1.05, .62), '#8fe3d2', .06 * s, .2, pi / 2 - s * 1.0)
        piece(petalshape(.7, .36), '#d6f5c4', .06 * s, .2, pi / 2 - s * 1.0, .10)
        piece(petalshape(.8, .48), '#54bfae', .05 * s, .05, pi / 2 - s * 1.95)
        w.line([(u + s * (.05 + .3 * t), z + .55 + .5 * t - .18 * t * t) for t in np.linspace(0, 1, 9)], .018, lead, .14)
    egg_ = lambda a, b: [(a * math.cos(t), b * math.sin(t)) for t in np.linspace(0, 2 * pi, 33)[:-1]]
    piece(egg_(.3, .3), '#ffd96a', 0, -.5, 0, .11, .7, .012)
    piece(egg_(.19, .36), '#ffc23a', 0, -.42, 0, .13, 1.25)
    piece(egg_(.17, .25), '#7a3b2a', 0, .12, 0, .14, .6)
    piece(egg_(.15, .13), '#c4563a', 0, .43, 0, .14, .8)
    for y in (-.3, -.48): w.line([(u - .17, z + y), (u + .17, z + y)], .014, lead, .17)
