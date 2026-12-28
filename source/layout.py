"""Writes world.json: python3 source/layout.py. The floor plan and everything that stands in the garden."""
import json, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
have = lambda n: os.path.exists(os.path.join(root, 'assets', n + '.glb'))
rows = ["11111111111", "11111111111"] + ["11000000000"] * 7 + ["1100000000x", "110000000xx"]
O = []
def put(id, kind, x, y, name, rot=4, **k): O.append(dict(id=id, kind=kind, x=x, y=y, rot=rot, name=name, **k))
def model(id, m, x, y, w, d, h, name, stock, rot=4):
    if have(m): put(id, 'model', x, y, name, rot, model=m, width=w, depth=d, height=h, solid=True)
    elif stock: put(id, stock, x, y, name, rot)
put('start', 'spawn', 5, 8, 'Garden gate', 0)
for id, x, y in (('rose', 0, 9), ('iris', 0, 4), ('lily', 0, 0), ('marigold', 5, 0), ('violet', 10, 0), ('poppy', 10, 5), ('fern', 8, 8), ('bluebell', 3, 10)):
    put(id, 'light', x, y, id.capitalize() + ' lantern', on=True)
if have('moonflower'): model('moonflower', 'moonflower', 4, 4, 3, 3, 3, 'Moonflower', None)
else: put('moonflower', 'table', 4, 5, 'Moonflower')
put('dew-left', 'crystal', 1, 1, 'Moon dew')
put('dew-right', 'crystal', 9, 2, 'Moon dew')
# Dressing: along the edges, never in the way.
model('hive', 'hive', 2, 0, 1, 1, 1.9, 'Firefly house', 'shelves')
model('cart', 'cart', 7, 0, 2, 1, 1.6, 'Potting bench', None)
model('trough-tulip', 'tulips', 0, 6, 1, 2, .9, 'Tulip trough', 'plant', 2 if False else 4)
model('trough-blue', 'bluebells', 10, 7, 1, 2, .9, 'Bluebell trough', 'plant')
model('trough-moon', 'moonbells', 5, 10, 2, 1, .9, 'Moonbell trough', None)
put('palm', 'palm', 0, 2, 'Salon palm')
put('fern-pot', 'plant', 10, 2, 'Green fern')
world = dict(format='loaded-studio/1', title='Firefly Night Shift', slug='firefly-night-shift',
    description='Keep the firefly lanterns awake until dawn. If four are asleep at once, the garden goes dark.',
    mode='custom', category='game', seconds=100, points=10, palette='midnight', surface='stone', skyline=not have('room'), rows=rows, objects=O)
if have('room'): world['shell'] = 'room'
if have('gardener'): world['avatar'] = 'gardener'
json.dump(world, open(os.path.join(root, 'world.json'), 'w'), indent=2)
