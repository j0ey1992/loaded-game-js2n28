"""The things that stand in the night garden, and the gardener. loaded.py run source/garden.py [names]
Every piece looks towards -Y; one unit is one tile."""
import sys, os, math, random
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path[:0] = [os.path.join(ROOT, 'plugins/loaded-creator/skills/furniture/workshop'), os.path.join(ROOT, 'sdk')]
import bpy
import kit
from kit import *
from examples import paint as _paint, shape, hull, joint
P_ = {}
def paint(n, *a, **k):
    if n not in P_: P_[n] = _paint(n, *a, **k)
    return P_[n]


def tinted(name='Tinted', gloss=.45, glow=0):
    """A surface that takes its colours from the shape itself."""
    if name in P_: return P_[name]
    m = _paint(name, 'ffffff', 0, gloss); n = m.node_tree; a = n.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    n.links.new(a.outputs['Color'], n.nodes['Principled BSDF'].inputs['Base Color'])
    if glow:
        n.nodes['Principled BSDF'].inputs['Emission Color'].default_value = lin(glow); n.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .22
    P_[name] = m; return m


def petal(V, F, C, M, L, W, c0, c1, lift=.4, curl=.3, cup=.25, nu=10, nv=6, tip=.6, thick=.012):
    """A thick petal along +x, from colour c0 at the root to c1 at the tip."""
    a, b = lin(c0)[:3], lin(c1)[:3]
    for side in (1, -1):
        o = len(V)
        for i in range(nu + 1):
            u = i / nu; w = W * max(.06, math.sin(pi * min(1, u * .94 + .04)) ** tip)
            for j in range(nv + 1):
                v = j / nv * 2 - 1
                z = L * (lift * u - curl * u ** 3) + cup * W * v * v * .5 + side * thick * (1 - abs(v)) * .8
                V.append(tuple(M @ Vector((L * u, v * w / 2, z)))); k = u ** .9; s = 1 - .22 * (1 - abs(v)) ** 6
                C.append((*[(p + (q - p) * k) * s for p, q in zip(a, b)], 1))
        F += [(o + i * (nv + 1) + j, o + (i + 1) * (nv + 1) + j, o + (i + 1) * (nv + 1) + j + 1, o + i * (nv + 1) + j + 1)[::side] for i in range(nu) for j in range(nv)]


def leaf(V, F, C, p, az, el, L, W, c0='0f4d38', c1='3fae66', curl=.45):
    petal(V, F, C, Matrix.Translation(p) @ Matrix.Rotation(az, 4, 'Z') @ Matrix.Rotation(-el, 4, 'Y'), L, W, c0, c1, .0, curl, .5, 8, 4, .75, .008)


def turned(prof, x, y, z, m, seg=48): return lathe(prof, x, y, z, m, seg)
def pearl(r, x, y, z, m): return lathe([(max(1e-4, r * math.cos(t)), r + r * math.sin(t)) for t in np.linspace(-pi / 2, pi / 2, 13)], x, y, z - r, m, 24, cap=False)
def oval_(rx, ry, rz, x, y, z, m, M=Matrix()):
    o = pearl(1, 0, 0, 0, m); o.matrix_world = Matrix.Translation((x, y, z)) @ M @ Matrix.Diagonal((rx, ry, rz, 1)) @ Matrix.Translation((0, 0, -1)); return o


def moonflower():
    """The great flower in its basin of nectar: the place to fill up."""
    stone = paint('Moonstone', 'a9b8c4', 0, .5); deep = paint('Wet slate', '2b4252', 0, .4); copper = paint('Copper', 'd08a48', .75, .3)
    teal = paint('Sea glaze', '1f8a80', 0, .2); nectar = paint('Nectar', 'ffb52e', 0, .12, .75); drop = paint('Drop', 'ffd768', 0, .15, 1.2)
    turned([(1.44, 0), (1.46, .03), (1.46, .10), (1.40, .13), (1.30, .15), (1.27, .20), (1.27, .40), (1.33, .44)], 0, 0, 0, deep, 96)
    for i in range(24):  # upright glazed tiles round the basin
        a = i * pi / 12; box(.29, .05, .25, 1.285 * math.sin(a), -1.285 * math.cos(a), .165, teal if i % 2 else paint('Sea glaze light', '39b3a0', 0, .2), .018, 2, rz=a)
    turned([(1.27, .42), (1.42, .42), (1.45, .45), (1.45, .52), (1.41, .56), (1.18, .56), (1.14, .53), (1.14, .36)], 0, 0, 0, stone, 96)
    tube([(1.30 * math.cos(t), 1.30 * math.sin(t), .562) for t in np.linspace(0, 2 * pi, 65)[:-1]], .022, copper, closed=True, res=2)
    turned([(1.16, .40), (1.16, .47)], 0, 0, 0, nectar, 64)
    for r, z in ((.62, .474), (.88, .474)): tube([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * pi, 49)[:-1]], .012, drop, closed=True, res=1)
    # Roots, three stems wound together, and broad leaves lying over the rim.
    stem = paint('Stem', '2f7d52', 0, .4); pale = paint('Stem light', '66bd74', 0, .4)
    turned([(.46, .40), (.42, .52), (.30, .60), (.16, .66)], 0, 0, 0, paint('Moss', '2c5b34', 0, .8), 32)
    for k in range(3):
        tube([((.13 - .05 * t) * math.cos(t * 5 + k * 2.09) + .16 * t * t, (.13 - .05 * t) * math.sin(t * 5 + k * 2.09) - .16 * t * t, .5 + 1.12 * t) for t in np.linspace(0, 1, 20)], .062, pale if k == 1 else stem, res=3)
    V, F, C = [], [], []
    for i in range(9):
        a = i * 2 * pi / 9 + .25; leaf(V, F, C, (.16 * math.cos(a), .16 * math.sin(a), .62), a, .62 + .12 * (i % 2), 1.12, .46, '0c4636', '43b56c' if i % 2 else '2b9460', .62)
    coloured(V, F, C, tinted())
    # The bloom looks at the room: three rings of petals round a heart of light.
    up = Vector((.55, -.55, 1.15)).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); M = Matrix.Translation((.17, -.17, 1.62)) @ up
    V, F, C = [], [], []
    for n, L, W, lift, curl, c0, c1, off in ((9, 1.02, .50, .30, .36, '6a4fd0', 'cdbcff', 0), (9, .82, .42, .62, .34, '9a7cf0', 'f1eaff', .35), (7, .52, .32, 1.05, .30, 'ffc7ec', 'fffaf0', .1)):
        for i in range(n): petal(V, F, C, M @ Matrix.Rotation(i * 2 * pi / n + off, 4, 'Z') @ Matrix.Translation((.07, 0, 0)), L, W, c0, c1, lift, curl, .35)
    coloured(V, F, C, tinted('Petals', .5, '#8f7be8'))
    o = pearl(.19, 0, 0, 0, nectar); o.matrix_world = M @ T(0, 0, .12)
    for i in range(14):
        a = i * 2.4; r = .05 + .013 * i; e = M @ Vector((r * math.cos(a), r * math.sin(a), .40 - .010 * i)); b = M @ Vector((r * .6 * math.cos(a), r * .6 * math.sin(a), .1)); tube([b, e], .012, copper, res=1); pearl(.04, *e, drop)
    # Two buds still closed.
    for x, y, h, t in ((-.62, .12, 1.15, .5), (.1, .62, 1.25, -.4)):
        tube([(x * .2, y * .2, .6), (x * .55, y * .55, h * .85), (x, y, h)], .04, stem, res=2); V, F, C = [], [], []
        for i in range(5): petal(V, F, C, Matrix.Translation((x, y, h - .02)) @ Matrix.Rotation(i * 2 * pi / 5 + t, 4, 'Z') @ Matrix.Rotation(-1.0, 4, 'Y'), .40, .26, '3f8f5c', 'c6b4ff', .1, .55, .6)
        coloured(V, F, C, tinted())
        turned([(.11, 0), (.09, .06), (.03, .1)], x, y, h - .06, pale, 16)
    for i, (x, y) in enumerate(((.8, -.55), (.35, -.95), (.95, .2), (-.75, -.6))): pearl(.055, x, y, .485, drop)


def hive():
    """A tall house for fireflies with round lit doors."""
    wood = paint('Honey oak', 'a8642f', 0, .5); dark = paint('Walnut', '4d2b22', 0, .5); roof = paint('Verdigris', '2f9a88', .3, .4); brass = paint('Brass', 'e0a040', .7, .3)
    lit = paint('Lit door', 'ffc648', 0, .3, 1.3); cream = paint('Cream', 'f0dfba', 0, .6)
    for sx in (-1, 1):
        for sy in (-1, 1): box(.09, .09, .32, sx * .27, sy * .25, 0, dark, .02, 2); box(.105, .105, .05, sx * .27, sy * .25, 0, brass, .012, 2)
    box(.80, .74, .07, 0, 0, .27, dark, .025, 2)
    for k in range(3):
        z = .34 + k * .34; w = .70 - k * .05
        box(w, w - .06, .31, 0, 0, z, (wood, cream, wood)[k], .035, 3); box(w + .08, w + .02, .045, 0, 0, z + .30, dark, .018, 2)
        for f in range(4):
            a = f * pi / 2; d = (w - .06) / 2 if f % 2 == 0 else w / 2; mw = Matrix.Rotation(a, 4, 'Z')
            for x in ((-.15, .15) if k != 1 else (0,)):
                r = .075 if k != 1 else .105
                for rad, h, m in ((r + .03, .022, brass), (r, .032, lit)):
                    o = turned([(rad, 0), (rad, h * .7), (rad - .008, h)], 0, 0, 0, m, 24); o.matrix_world = mw @ T(x, -d, z + .165, rx=pi / 2)
                q = pearl(.018, 0, 0, 0, dark); q.matrix_world = mw @ T(x, -d - .03, z + .165 - r - .055)
    z = 1.38
    for k in range(4):  # a stepped copper roof
        turned([(.52 - k * .115, 0), (.53 - k * .115, .02), (.40 - k * .115, .15)], 0, 0, z + k * .115, roof if k % 2 == 0 else paint('Verdigris light', '4bbfa6', .3, .4), 8)
    pearl(.07, 0, 0, 1.92, brass); pearl(.035, 0, 0, 2.01, lit)


def trough(w, body, band):
    """A planter w tiles long, lying along x."""
    d = w / 2
    box(w - .12, .60, .40, 0, 0, .07, body, .05, 3); box(w - .04, .68, .075, 0, 0, .42, band, .03, 3); box(w - .08, .64, .06, 0, 0, .10, band, .02, 2)
    box(w - .16, .54, .03, 0, 0, .475, paint('Earth', '33211c', 0, .95), .01, 1)
    for sx in (-1, 1):
        for sy in (-1, 1): pearl(.07, sx * (d - .17), sy * .22, .065, band)
    n = int(w / .4)
    for i in range(n):
        for s in (-1, 1): box(.24, .02, .19, (i - (n - 1) / 2) * (w - .3) / n, s * .30, .19, paint('Inlay', '2f9a88', 0, .3), .02, 2)


def flowers(w, n, q):
    return [((i + .5) / n * (w - .3) - (w - .3) / 2 + q.uniform(-.04, .04), (.14 if i % 2 else -.14) + q.uniform(-.04, .04)) for i in range(n)]


def side(make):
    """Turn a piece made along x so that it lies along y."""
    make()
    for o in list(bpy.context.scene.objects): o.matrix_world = Matrix.Rotation(pi / 2, 4, 'Z') @ o.matrix_world


def tulips():
    def make():
        trough(2, paint('Terracotta', 'b55c3c', 0, .6), paint('Copper', 'd08a48', .7, .3)); q = random.Random(4); V, F, C = [], [], []
        for i, (x, y) in enumerate(flowers(2, 11, q)):
            h = q.uniform(.86, 1.04); tube([(x, y, .48), (x * 1.02, y * 1.1, h)], .02, paint('Stem', '3a8a4f', 0, .5), res=2)
            for k in range(3): leaf(V, F, C, (x, y, .5), q.uniform(0, 6.28), 1.0, .36, .13)
            c = (('c42848', 'ff7a8a'), ('e0661e', 'ffc05a'), ('a21f58', 'f56aa8'))[i % 3]
            for r in range(2):
                for k in range(3): petal(V, F, C, Matrix.Translation((x * 1.02, y * 1.1, h - .02)) @ Matrix.Rotation(k * 2.094 + r * 1.047 + i, 4, 'Z') @ Matrix.Rotation(-1.02 - r * .1, 4, 'Y'), .27, .23, *c, .1, .35, .8, 6, 4)
        coloured(V, F, C, tinted())
    side(make)


def bluebells():
    def make():
        trough(2, paint('Night blue', '2c4a86', 0, .35), paint('Silver', 'c4d2dc', .5, .35)); q = random.Random(9); V, F, C = [], [], []
        for i, (x, y) in enumerate(flowers(2, 8, q)):
            h = q.uniform(.88, 1.1); s = -1 if i % 2 else 1; L = [(x, y, .48), (x, y + .02 * s, h * .85), (x + .05 * s, y, h), (x + .18 * s, y, h - .02)]
            tube(L, .018, paint('Stem', '3a8a4f', 0, .5), res=2)
            for k in range(4): leaf(V, F, C, (x, y, .5), k * 1.57 + i, .9, .40, .10)
            for (bx_, bz) in ((.20 * s, h - .04), (.08 * s, h - .06), (.0, h - .22)):
                c = ('3650c8', '86a8ff') if i % 3 else ('6a42c4', 'c0a0ff')
                turned([(.02, .0), (.06, -.03), (.075, -.09), (.10, -.15)][::-1], x + bx_, y, bz, paint('Bell' + c[1], c[1], 0, .45), 12)
                pearl(.022, x + bx_, y, bz - .15, paint('Bell heart', 'ffe08a', 0, .3, .8))
        coloured(V, F, C, tinted())
    side(make)


def moonbells():
    trough(2, paint('Sea glaze dark', '17695f', 0, .3), paint('Copper', 'd08a48', .7, .3)); q = random.Random(2); V, F, C = [], [], []
    for i, (x, y) in enumerate(flowers(2, 9, q)):
        h = q.uniform(.68, .86); tube([(x, y, .48), (x, y, h)], .02, paint('Stem', '3a8a4f', 0, .5), res=2)
        for k in range(3): leaf(V, F, C, (x, y, .5), q.uniform(0, 6.28), .7, .38, .16)
        c = ('d9c9ff', 'ffffff') if i % 2 else ('ffd9a0', 'fff6dc')
        for k in range(7): petal(V, F, C, Matrix.Translation((x, y, h)) @ Matrix.Rotation(k * .8976 + i, 4, 'Z'), .20, .13, *c, .45, .4, .4, 5, 2)
        pearl(.05, x, y, h + .035, paint('Eye', 'ffbf3a', 0, .3, .7))
    coloured(V, F, C, tinted())


def cart():
    """A potting bench: pots, a watering can and a jar of nectar."""
    wood = paint('Honey oak', 'a8642f', 0, .5); light = paint('Oak light', 'c98444', 0, .5); dark = paint('Walnut', '4d2b22', 0, .5); terra = paint('Terracotta', 'c4643f', 0, .65); brass = paint('Brass', 'e0a040', .7, .3); green = paint('Enamel', '1f8f86', .1, .25)
    for sx in (-1, 1):
        for sy in (-1, 1): box(.10, .10, .66, sx * .84, sy * .29, 0, dark, .02, 2)
        box(.09, .09, .92, sx * .84, .33, .70, dark, .02, 2)
    for i in range(4): box(1.88, .165, .07, 0, -.27 + i * .18, .64, wood if i % 2 else light, .02, 2)
    for i in range(3): box(1.70, .19, .05, 0, -.2 + i * .2, .20, wood, .015, 2)
    box(1.80, .05, .13, 0, -.33, .53, dark, .015, 2); box(1.84, .26, .06, 0, .25, 1.30, light, .02, 2); box(1.80, .04, .12, 0, .36, .98, wood, .015, 2)
    V, F, C = [], [], []
    def pot(x, y, z, s, sort):
        turned([(.10 * s, 0), (.145 * s, .19 * s), (.165 * s, .19 * s), (.165 * s, .25 * s), (.13 * s, .25 * s), (.12 * s, .21 * s)], x, y, z, terra, 24)
        for k in range(7): leaf(V, F, C, (x, y, z + .21 * s), k * .9, .8 + .3 * (k % 2), .30 * s, .15 * s, *sort)
    pot(-.62, .02, .71, 1.15, ('0f4d38', '56c06a')); pot(-.3, .16, .71, .8, ('7a2350', 'e0709a'))
    pot(-.6, .25, 1.36, .8, ('0f4d38', '8fd06a')); pot(-.2, .25, 1.36, .7, ('1c5a6a', '5ac0c0')); pot(.62, .25, 1.36, .9, ('0f4d38', '43b56c'))
    for i in range(3): turned([(.13, 0), (.17, .2), (.19, .2), (.19, .26)], -.52 + i * .05, 0, .25 + i * .07, terra, 24)
    coloured(V, F, C, tinted())
    turned([(.17, 0), (.175, .03), (.16, .26), (.10, .30), (.10, .33)], .22, -.04, .71, green, 32)  # the watering can
    tube([(.36, -.04, .78), (.52, -.04, .93), (.60, -.04, 1.08)], .032, green, res=2); o = turned([(.04, 0), (.08, .05)], 0, 0, 0, brass, 20); o.matrix_world = T(.60, -.04, 1.07, 0, .55)
    tube([(.08, -.04, .80), (-.05, -.04, .92), (.02, -.04, 1.08), (.2, -.04, 1.10)], .024, brass, res=2)
    turned([(.10, 0), (.115, .02), (.115, .19), (.08, .23)], .72, -.12, .71, paint('Nectar', 'ffb52e', 0, .15, .8), 24); turned([(.09, 0), (.09, .05)], .72, -.12, .94, dark, 24)
    box(.30, .32, .20, .35, 0, .25, dark, .02, 2); box(.33, .35, .04, .35, 0, .33, brass, .01, 1)


def gardener():
    """The night gardener: a wide straw hat, big gloves, and a jar of fireflies on the back."""
    skin = paint('Skin', 'c47b4e', 0, .55); blush = paint('Blush', 'd9785a', 0, .6); hair = paint('Hair', '3a1d2b', 0, .5); straw = paint('Straw', 'f0be58', 0, .7); weave = paint('Weave', 'd2933a', 0, .7); band = paint('Band', '7a55d8', 0, .5)
    denim = paint('Overalls', '1f7f78', 0, .6); denim2 = paint('Overalls dark', '145a5a', 0, .6); shirt = paint('Shirt', 'f3e3c0', 0, .7); stripe = paint('Stripe', 'e2703c', 0, .6)
    boot = paint('Boot', 'e09a2c', 0, .3); sole = paint('Sole', '3a2a34', 0, .6); glove = paint('Glove', 'f7e9d0', 0, .6); brass = paint('Brass', 'e8ac48', .5, .3); ink = paint('Ink', '20131f', 0, .2); white = paint('White', 'ffffff', 0, .3, .5)
    S = bpy.context.scene
    for s in (-1, 1):
        x = s * .145; side_ = 'L' if s < 0 else 'R'; old = set(S.objects)
        shape('Sole', (x, -.05, .035), sole, (.25, .37, .07), .03); shape('Boot', (x, -.045, .125), boot, (.235, .35, .16), .07); shape('Boot leg', (x, .02, .225), boot, (.20, .215, .15), .05); shape('Boot rim', (x, .02, .295), sole, (.215, .23, .045), .02)
        shin = joint('LS_Knee_' + side_, (x, 0, .25), set(S.objects) - old); old = set(S.objects)
        shape('Leg', (x, 0, .345), denim2, (.20, .22, .15), .05)
        joint('LS_Hip_' + side_, (x, 0, .40), (set(S.objects) - old) | {shin})
    hull('Trousers', denim, [(.34, .40, .28, .09, 0), (.41, .50, .36, .13, 0), (.52, .50, .37, .14, 0), (.56, .46, .34, .13, 0)])
    hull('Shirt', shirt, [(.52, .47, .345, .13, 0), (.64, .46, .33, .13, 0), (.74, .38, .28, .12, 0), (.79, .26, .22, .10, 0)])
    shape('Bib', (0, -.158, .62), denim, (.29, .07, .20), .03); shape('Pocket', (0, -.198, .60), denim2, (.17, .03, .10), .014); shape('Sprig', (.03, -.205, .675), paint('Leafy', '6fd06a', 0, .5), (.04, .02, .10), .01, (0, .3, 0))
    for s in (-1, 1):
        shape('Strap', (s * .115, -.13, .735), denim2, (.06, .07, .13), .02, (-.5, 0, 0)); shape('Button', (s * .105, -.2, .70), brass, (.05, .025, .05), style='oval')
        old = set(S.objects)
        shape('Sleeve', (s * .285, 0, .66), shirt, (.19, .20, .20), .07, (0, -s * .35, 0)); shape('Cuff', (s * .325, 0, .575), stripe, (.17, .18, .05), .02, (0, -s * .3, 0)); shape('Arm', (s * .34, -.01, .53), skin, (.12, .13, .12), .04)
        shape('Glove cuff', (s * .35, -.02, .475), stripe, (.17, .18, .05), .02); shape('Glove', (s * .355, -.035, .40), glove, (.20, .22, .19), .08); shape('Thumb', (s * .285, -.10, .43), glove, (.08, .10, .11), .035)
        joint('LS_Shoulder_' + ('L' if s < 0 else 'R'), (s * .27, 0, .72), set(S.objects) - old)
    # The jar of fireflies.
    shape('Rack', (0, .215, .60), sole, (.32, .07, .34), .03)
    o = turned([(.13, 0), (.165, .03), (.165, .27), (.13, .32), (.12, .34)], 0, .33, .44, paint('Jar', 'ffc43e', 0, .12, .7), 32); turned([(.135, 0), (.14, .02), (.14, .06), (.12, .07)], 0, .33, .77, brass, 32); turned([(.175, 0), (.18, .02), (.175, .04)], 0, .33, .44, brass, 32); turned([(.174, 0), (.174, .035)], 0, .33, .60, brass, 32)
    for a, z in ((.6, .53), (1.6, .68), (2.5, .54), (1.1, .57)): pearl(.034, .15 * math.cos(a), .33 + .15 * math.sin(a), z, paint('Firefly', 'fffbe0', 0, .2, 1.3))
    # Neckerchief, head, hair.
    shape('Kerchief', (0, -.01, .79), band, (.36, .32, .09), .045, style='cyl'); shape('Knot', (.05, -.17, .765), band, (.11, .06, .09), .03, (0, .5, 0))
    hull('Head', skin, [(.80, .34, .30, .14, -.01), (.86, .54, .48, .21, -.01), (.98, .64, .56, .25, -.01), (1.12, .64, .56, .25, -.01), (1.25, .56, .50, .23, 0), (1.32, .36, .32, .15, 0)])
    hull('Hair', hair, [(.92, .50, .22, .10, .19), (1.0, .68, .36, .17, .13), (1.14, .69, .46, .21, .08), (1.24, .66, .58, .26, .0), (1.32, .5, .46, .21, 0)])
    for s in (-1, 1):
        shape('Fringe', (s * .17, -.255, 1.205), hair, (.27, .12, .13), .05, (0, s * .28, 0)); shape('Side lock', (s * .315, -.06, 1.06), hair, (.10, .22, .30), .045)
        shape('Bun', (s * .33, .16, .92), hair, (.24, .24, .24), style='oval'); shape('Bun tie', (s * .31, .14, 1.02), band, (.14, .14, .05), .02)
        shape('Eye', (s * .135, -.292, 1.055), ink, (.105, .05, .155), style='oval'); shape('Spark', (s * .135 + .022, -.318, 1.095), white, (.04, .02, .05), style='oval')
        shape('Brow', (s * .145, -.297, 1.158), hair, (.13, .03, .03), .012, (0, s * .16, 0)); shape('Cheek', (s * .225, -.262, .955), blush, (.10, .04, .065), style='oval')
    shape('Nose', (0, -.30, .985), blush, (.085, .07, .065), style='oval')
    tube([(-.065, -.284, .925), (-.03, -.297, .908), (.03, -.299, .906), (.085, -.284, .932)], .013, ink, res=2)
    # The hat, tipped back a little so that the face stays open.
    n = len(Item.cur.objs)
    turned([(.33, .03), (.50, -.02), (.535, -.015), (.535, .012), (.50, .02), (.36, .075), (.33, .12), (.30, .25), (.22, .31), (.02, .33)], 0, 0, 0, straw, 48)
    for r, z in ((.525, -.003), (.44, .045), (.29, .262), (.17, .325)): tube([(r * math.cos(t), r * math.sin(t), z) for t in np.linspace(0, 2 * pi, 41)[:-1]], .014, weave, closed=True, res=2)
    turned([(.352, .07), (.355, .09), (.335, .155), (.325, .16)], 0, 0, 0, band, 48)
    V, F, C = [], [], []
    for i in range(6): petal(V, F, C, T(.24, -.265, .12) @ Matrix.Rotation(.75, 4, 'Z') @ Matrix.Rotation(1.25, 4, 'X') @ Matrix.Rotation(i * pi / 3, 4, 'Z'), .125, .10, 'c9b0ff', 'ffffff', .3, .2, .3, 5, 2)
    coloured(V, F, C, tinted()); pearl(.035, .262, -.30, .135, brass)
    M = T(0, .06, 1.265, -.27)
    for o in Item.cur.objs[n:]: o.matrix_world = M @ o.matrix_world


ALL = dict(moonflower=moonflower, hive=hive, cart=cart, tulips=tulips, bluebells=bluebells, moonbells=moonbells, gardener=gardener)
for name in ([a for a in sys.argv[1:] if a in ALL] or ALL):
    bpy.ops.wm.read_factory_settings(use_empty=True); P_.clear(); kit.M.clear(); Item('piece', 0, 0, 4)
    ALL[name]()
    f = os.path.join(ROOT, 'assets', name + '.glb')
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_yup=True, export_apply=True, export_animations=False, export_skins=False, export_morph=False, export_cameras=False, export_lights=False, export_extras=False)
    print('MADE', name, os.path.getsize(f) // 1024, 'KB', flush=True)
