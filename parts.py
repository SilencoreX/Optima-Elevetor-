import bpy, math, random
from mathutils import Vector
import lib
from lib import *

def join(objs, name):
    objs = [o for o in objs if o is not None]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.object; o.name = name; return o

def bar(a, b, r, m, v=12):
    a = Vector(a); b = Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o

def buttons(M, cx, cy, z0, nrows, ncols, pitch, face=-1, r=.017, name='btn'):
    """round brass-ringed LED buttons on a panel facing -Y (face=-1)"""
    out = []
    for i in range(nrows):
        for j in range(ncols):
            x = cx + (j - (ncols - 1) / 2) * pitch; z = z0 + i * pitch
            out.append(cyl((x, cy, z), r + .004, .012, M['brassS'], (math.pi / 2, 0, 0), 32))
            out.append(cyl((x, cy + face * .004, z), r - .003, .012, M['warm'] if (i + j) % 3 == 0 else M['inox'], (math.pi / 2, 0, 0), 32))
    return join(out, name)

# ---------------------------------------------------------------- cabin
def cabin(M, kind='passenger', open_=0.0, rt=False):
    """cabin centred on origin, floor z=0, doors face -Y. returns dict(root, doorL, doorR)"""
    if kind == 'hospital': W, D, H = 1.55, 2.45, 2.45
    else: W, D, H = 1.7, 1.55, 2.4
    R = empty('cabin_' + kind); parts = []
    side = M['steel'] if kind == 'hospital' else M['glass']
    back = M['inox'] if kind == 'hospital' else M['wood']
    parts.append(box((0, 0, .05), (W, D, .1), M['marble'] if kind == 'passenger' else M['check'], .01, 'floor'))
    for sx in (-1, 1): parts.append(box((sx * (W / 2 - .03), 0, .11), (.05, D - .02, .02), M['brassS'], 0))
    parts.append(box((0, D / 2 - .03, .11), (W - .06, .05, .02), M['brassS'], 0))
    parts.append(box((0, 0, H - .035), (W, D, .07), M['ceil'], .01, 'ceiling'))
    parts.append(box((0, 0, H - .075), (W - .5, D - .5, .02), M['led'], 0, 'ceilLED'))
    for sx in (-1, 1):
        for sy in (-1, 1): parts.append(box((sx * (W / 2 - .03), sy * (D / 2 - .03), H / 2 + .05), (.07, .07, H - .1), M['brass'], .01, 'post'))
    parts.append(box((0, D / 2 - .03, H / 2 + .05), (W - .1, .035, H - .16), back, .004, 'back'))
    for k in range(-2, 3): parts.append(box((k * .3, D / 2 - .05, H / 2 + .05), (.012, .01, H - .22), M['brassS'], 0, 'strip'))
    for sx in (-1, 1):
        parts.append(box((sx * (W / 2 - .03), 0, H / 2 + .05), (.03, D - .1, H - .16), side, .003, 'side'))
        parts.append(box((sx * (W / 2 - .03), 0, .15), (.05, D - .1, .1), M['steelD'], .004, 'skirt'))
    # handrails
    for (a, b) in (((-W / 2 + .1, D / 2 - .09, .9), (W / 2 - .1, D / 2 - .09, .9)), ((-W / 2 + .09, -D / 2 + .3, .9), (-W / 2 + .09, D / 2 - .09, .9)), ((W / 2 - .09, -D / 2 + .3, .9), (W / 2 - .09, D / 2 - .09, .9))):
        parts.append(bar(a, b, .018, M['brassS'], 24))
    # front: header, jambs
    parts.append(box((0, -D / 2 + .03, H - .12), (W, .08, .24), M['steel'], .006, 'header'))
    parts.append(box((0, -D / 2 + .005, H - .12), (.34, .02, .12), M['black'], .004, 'disp'))
    parts.append(text('12', (0, -D / 2 - .008, H - .13), .075, M['digit'], .004, (math.pi / 2, 0, 0), None))
    # arrows
    for sx in (-1, 1): parts.append(box((sx * .12, -D / 2 - .006, H - .12), (.02, .004, .05), M['digit'], 0))
    jw = .09
    for sx in (-1, 1): parts.append(box((sx * (W / 2 - jw / 2), -D / 2 + .03, H / 2 - .1), (jw, .07, H - .3), M['steel'], .006, 'jamb'))
    parts.append(box((0, -D / 2 + .03, .03), (W - .1, .07, .06), M['steelD'], .004, 'sill'))
    # COP on right jamb
    cop = box((W / 2 - jw / 2, -D / 2 - .004, 1.05), (.075, .012, .86), M['black'], .003, 'cop')
    parts.append(cop)
    parts.append(buttons(M, W / 2 - jw / 2, -D / 2 - .012, .72, 5, 1, .1, -1, .017, 'copbtn'))
    parts.append(box((W / 2 - jw / 2, -D / 2 - .01, 1.43), (.05, .004, .03), M['digit'], 0, 'copdisp'))
    parts.append(text('OPTIMA', (-W / 2 + jw + .12, -D / 2 - .009, H - .12), .033, M['brassS'], .003, (math.pi / 2, 0, 0), None, 'LEFT', 1.15))
    # doors
    dw = (W - 2 * jw) / 2 + .01
    DL = empty('DoorL', (-(dw / 2) - open_ * dw * .98 + 0, -D / 2 + .05, H / 2 - .12))
    DR = empty('DoorR', ((dw / 2) + open_ * dw * .98, -D / 2 + .05, H / 2 - .12))
    for E, s in ((DL, -1), (DR, 1)):
        p = [box((0, 0, 0), (dw, .035, H - .3), M['inox'], .004, 'door'),
             box((s * -dw / 2 + s * .0, -.02, 0), (.012, .006, H - .36), M['orange'], 0, 'stripe'),
             box((0, -.019, 0), (dw - .08, .004, H - .42), M['steel'], 0, 'inlay')]
        for z in (-.0,): pass
        for q in p: q.location += E.location
        join_o = join(p, 'door_' + ('L' if s < 0 else 'R'))
        # move origin to E
        bpy.context.view_layer.update()
        join_o.parent = E; join_o.matrix_parent_inverse = E.matrix_world.inverted()
        parts.append(E)
    parts = [p for p in parts if p is not None]
    # parent everything except door empties
    parent([p for p in parts if p not in (DL, DR)], R); parent([DL, DR], R)
    return dict(root=R, DL=DL, DR=DR, W=W, D=D, H=H)

# ---------------------------------------------------------------- traction machine
def machine(M, loc=(0, 0, 0), ropes_down=3.0):
    R = empty('machine'); P = []
    # bedplate & beams
    for sy in (-.55, .55): P.append(box((0, sy, .07), (2.6, .2, .14), M['paint'], .008, 'beam'))
    P.append(box((0, 0, .17), (1.7, 1.45, .06), M['steelD'], .01, 'plate'))
    for sx in (-.75, .75): P.append(box((sx, 0, .5), (.12, .9, .6), M['paint'], .01, 'stand'))
    # motor housing (gearless PM) behind sheave
    pivz = .95
    mot = lathe([(0, -.05), (.62, -.05), (.66, -.02), (.66, .26), (.6, .3), (.0, .3)], (0, .05, pivz), M['slate'], 96, 'motor')
    P.append(mot)
    for k in range(16):
        t = k * math.pi * 2 / 16
        P.append(box((.64 * math.cos(t), .17, pivz + .64 * math.sin(t)), (.035, .24, .05), M['steelD'], .003, 'fin')); P[-1].rotation_euler = (0, -t, 0)
    # sheave with 5 grooves
    GY = [-.24, -.12, 0, .12, .24]
    prof = [(.45, -.31), (.92, -.31), (.94, -.29)]
    for y in GY: prof += [(.94, y - .042), (.86, y - .012), (.86, y + .012), (.94, y + .042)]
    prof += [(.94, .29), (.92, .31), (.45, .31), (.45, -.31)]
    sheave = lathe(prof, (0, -.38, pivz), M['iron'], 128, 'sheave'); P.append(sheave)
    P.append(torus((0, -.69, pivz), .93, .012, M['brassS'], (math.pi / 2, 0, 0)))
    P.append(cyl((0, -.693, pivz), .56, .05, M['paint'], (math.pi / 2, 0, 0), 96))
    P.append(cyl((0, -.72, pivz), .26, .08, M['brass'], (math.pi / 2, 0, 0), 96))
    P.append(cyl((0, -.77, pivz), .12, .06, M['inox'], (math.pi / 2, 0, 0), 64))
    for i in range(12):
        t = i * math.pi / 6; P.append(hexbolt((.74 * math.cos(t), -.71, pivz + .74 * math.sin(t)), .036, M['steel'], (math.pi / 2, 0, 0), .035))
    for i in range(6):
        t = i * math.pi / 3; P.append(hexbolt((.19 * math.cos(t), -.785, pivz + .19 * math.sin(t)), .024, M['iron']))
    # brake drum + pads (orange calipers)
    P.append(lathe([(.30, .30), (.50, .30), (.50, .52), (.30, .52)], (0, .24, pivz), M['steelD'], 64, 'drum'))
    for sx in (-1, 1):
        P.append(box((sx * .55, .75, pivz), (.2, .34, .34), M['orange'], .02, 'caliper'))
        P.append(box((sx * .43, .75, pivz), (.06, .3, .26), M['black'], .004, 'pad'))
        P.append(cyl((sx * .66, .75, pivz), .05, .16, M['steel'], (0, math.pi / 2, 0), 32))
    # encoder / cabinet
    P.append(cyl((0, 1.0, pivz), .1, .14, M['inox'], (math.pi / 2, 0, 0), 32))
    # ropes wrapped over the top, down both sides
    for y in GY:
        pts = [(-.9 + 0.0, -.38 + y, pivz - ropes_down), (-.9, -.38 + y, pivz)]
        for k in range(1, 40):
            a = math.pi - k * math.pi / 39
            pts.append((.9 * math.cos(a) * 1.0, -.38 + y, pivz + .9 * math.sin(a)))
        pts.append((.9, -.38 + y, pivz - ropes_down))
        cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .017; cu.bevel_resolution = 3
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        o = bpy.data.objects.new('rope', cu); S_link(o); cu.materials.append(M['rope']); P.append(o)
    # floor slab with rope opening
    for (cx, sx_, cy, sy_) in ((-1.9, 1.0, 0, 3.0), (1.9, 1.0, 0, 3.0)): P.append(box((cx, cy, -.12), (sx_, sy_, .24), M['conc'], 0, 'slabx'))
    for cy, sy_ in ((-1.45, 0.6), (1.45, 0.6)): P.append(box((0, cy, -.12), (3.2, sy_, .24), M['conc'], 0, 'slaby'))
    parent(P, R); R.location = loc; return R

def S_link(o):
    lib.S.collection.objects.link(o)

# ---------------------------------------------------------------- products
def passenger(M):
    c = cabin(M, 'passenger', open_=.42)
    R = empty('passenger'); parent([c['root']], R)
    # guide rails + base frame
    P = []
    for sx in (-1, 1):
        P.append(box((sx * (c['W'] / 2 + .09), .1, c['H'] / 2), (.05, .09, c['H'] + .6), M['steelD'], .004, 'rail'))
    P.append(box((0, 0, -.1), (c['W'] + .5, c['D'] + .4, .12), M['paint'], .01, 'base'))
    P.append(box((0, 0, c['H'] + .08), (c['W'] + .24, c['D'] + .1, .1), M['paint'], .01, 'crosshead'))
    P.append(box((0, 0, -.2), (c['W'] + .7, c['D'] + .7, .1), M['black'], .01, 'pit'))
    parent(P, R); return R

def hospital(M):
    c = cabin(M, 'hospital', open_=.6)
    R = empty('hospital'); parent([c['root']], R)
    P = []
    W, D, H = c['W'], c['D'], c['H']
    # bumper rails + medical cross plate
    for sx in (-1, 1): P.append(box((sx * (W / 2 - .05), 0, .55), (.04, D - .12, .06), M['rubber'], .006, 'bumper'))
    P.append(box((0, D / 2 - .05, 1.5), (.5, .01, .5), M['white'], .01, 'crossplate'))
    P.append(box((0, D / 2 - .058, 1.5), (.3, .008, .09), M['red'], 0)); P.append(box((0, D / 2 - .058, 1.5), (.09, .008, .3), M['red'], 0))
    for sx in (-1, 1):
        P.append(box((sx * (W / 2 + .09), .1, H / 2), (.05, .09, H + .6), M['steelD'], .004, 'rail'))
    P.append(box((0, 0, -.1), (W + .5, D + .4, .12), M['paint'], .01, 'base'))
    P.append(box((0, 0, H + .08), (W + .24, D + .1, .1), M['paint'], .01, 'crosshead'))
    P.append(box((0, 0, -.2), (W + .7, D + .7, .1), M['black'], .01, 'pit'))
    # stretcher silhouette inside (a simple trolley bed)
    P.append(box((0, .2, .72), (.65, 1.75, .1), M['white'], .02, 'mattress'))
    P.append(box((0, .2, .62), (.62, 1.7, .05), M['inox'], .01, 'bedframe'))
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(cyl((sx * .27, .2 + sy * .75, .25), .02, .5, M['inox'], (0, 0, 0), 16))
            P.append(cyl((sx * .27, .2 + sy * .75, .08), .075, .045, M['rubber'], (0, math.pi / 2, 0), 32))
    parent(P, R); return R

def goods(M):
    R = empty('goods'); P = []
    W, D, H = 2.3, 2.9, 2.5
    P.append(box((0, 0, .08), (W, D, .16), M['check'], .01, 'deck'))
    P.append(box((0, -D / 2 - .01, .1), (W + .06, .06, .26), M['haz'], .004, 'hazard'))
    P.append(box((0, D / 2 + .01, .1), (W + .06, .06, .26), M['paint'], .004, 'hazardB'))
    # frame
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(box((sx * W / 2, sy * D / 2, H / 2 + .1), (.09, .09, H), M['yellow'], .006, 'post'))
    for z in (.7, 1.4):
        for sx in (-1, 1):
            P.append(bar((sx * W / 2, -D / 2, z + .1), (sx * W / 2, D / 2, z + .1), .022, M['paint']))
        P.append(bar((-W / 2, D / 2, z + .1), (W / 2, D / 2, z + .1), .022, M['paint']))
    P.append(box((0, 0, H + .1), (W + .12, D + .12, .1), M['yellow'], .01, 'roof'))
    # expanded-metal sides (vertical bars)
    for sx in (-1, 1):
        for k in range(0, 29):
            y = -D / 2 + .1 + k * (D - .2) / 28
            P.append(box((sx * W / 2, y, H / 2 + .1), (.014, .014, H - .15), M['steel'], 0, 'bar'))
    for k in range(0, 22):
        x = -W / 2 + .1 + k * (W - .2) / 21
        P.append(box((x, D / 2, H / 2 + .1), (.014, .014, H - .15), M['steel'], 0, 'bar'))
    # collapsible gate (front) - scissor lattice
    n = 9; gw = W - .1; zs = [.3 + j * .38 for j in range(6)]
    for i in range(n):
        x0 = -gw / 2 + i * gw / n; x1 = x0 + gw / n
        for j in range(5):
            P.append(bar((x0, -D / 2 - .05, zs[j] + .1), (x1, -D / 2 - .05, zs[j + 1] + .1), .011, M['steel']))
            P.append(bar((x1, -D / 2 - .05, zs[j] + .1), (x0, -D / 2 - .05, zs[j + 1] + .1), .011, M['steel']))
    P.append(box((0, -D / 2 - .05, 2.35), (W, .06, .12), M['yellow'], .006, 'gatehead'))
    P.append(box((0, -D / 2 - .06, .3), (W, .05, .3), M['steelD'], .006, 'gatefoot'))
    # capacity plate + controls
    P.append(box((W / 2 + .07, -D / 2 + .3, 1.3), (.04, .3, .24), M['black'], .004, 'plate'))
    P.append(box((W / 2 + .1, -D / 2 + .3, 1.3), (.01, .26, .2), M['orange'], .003, 'plate2'))
    # cargo: pallet + crates
    P.append(box((-.4, .5, .22), (1.0, 1.2, .12), M['wood'], .01, 'pallet'))
    P.append(box((-.4, .5, .55), (.9, 1.0, .55), M['conc'] if False else M['steelD'], .02, 'crate1'))
    P.append(box((.55, .65, .45), (.7, .7, .55), M['wood'], .02, 'crate2'))
    P.append(box((.5, -.35, .33), (.5, .5, .35), M['orange'], .02, 'crate3'))
    # rails & overhead
    for sx in (-1, 1): P.append(box((sx * (W / 2 + .13), 0, H / 2 + .35), (.07, .1, H + .9), M['steelD'], .004, 'rail'))
    P.append(box((0, 0, -.12), (W + .9, D + .8, .1), M['black'], .01, 'pit'))
    P.append(box((0, 0, H + 1.0), (W + .9, .18, .16), M['paint'], .01, 'topbeam'))
    for x in (-.6, -.3, 0, .3, .6): P.append(bar((x, 0, H + .15), (x, 0, H + 1.0), .016, M['rope']))
    P.append(cyl((0, 0, H + 1.12), .3, .1, M['iron'], (math.pi / 2, 0, 0), 64))
    parent(P, R); return R

def hydraulic(M):
    R = empty('hydraulic'); P = []
    W, D, H = 1.8, 1.6, 2.3
    # pit base
    P.append(box((0, 0, -.12), (W + 1.4, D + 1.4, .1), M['black'], .01, 'pit'))
    P.append(box((0, .1, .01), (1.0, 1.0, .1), M['steelD'], .015, 'base'))
    # cylinder + piston stages
    z0 = 2.35
    P.append(cyl((0, .1, .62), .14, 1.15, M['inox'], (0, 0, 0), 64, 'cylinder', .006))
    P.append(cyl((0, .1, .12), .17, .12, M['brass'], (0, 0, 0), 64, 'collar'))
    P.append(cyl((0, .1, 1.2), .165, .07, M['steel'], (0, 0, 0), 64, 'gland'))
    P.append(cyl((0, .1, (1.2 + z0) / 2), .1, z0 - 1.2, M['brassS'], (0, 0, 0), 64, 'ram'))
    P.append(cyl((0, .1, z0 - .06), .13, .09, M['iron'], (0, 0, 0), 64, 'ramhead'))
    # platform frame + cabin on it
    # platform frame + cabin on it
    P.append(box((0, 0, z0), (W, D, .12), M['paint'], .01, 'chassis'))
    P.append(box((0, 0, z0 + .09), (W - .1, D - .1, .08), M['check'], .006, 'floor'))
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(box((sx * (W / 2 - .03), sy * (D / 2 - .03), z0 + 1.2), (.06, .06, 2.3), M['brass'], .005, 'post'))
    for sx in (-1, 1):
        P.append(box((sx * (W / 2 - .03), 0, z0 + 1.2), (.03, D - .1, 2.2), M['glass'], .002, 'side'))
    P.append(box((0, D / 2 - .03, z0 + 1.2), (W - .1, .035, 2.2), M['inox'], .004, 'back'))
    P.append(box((0, 0, z0 + 2.33), (W, D, .07), M['ceil'], .01, 'ceil'))
    P.append(box((0, -D / 2 + .03, z0 + 2.2), (W, .08, .26), M['steel'], .006, 'header'))
    P.append(box((-W / 4 - .02, -D / 2 + .05, z0 + 1.15), (W / 2 - .12, .035, 2.0), M['inox'], .004, 'doorL'))
    P.append(box((W / 4 + .35, -D / 2 + .05, z0 + 1.15), (W / 2 - .12, .035, 2.0), M['inox'], .004, 'doorR'))
    P.append(box((-W / 4 - .02, -D / 2 + .07, z0 + 1.15), (.012, .006, 1.9), M['orange'], 0, 'stripe'))
    # guide rails
    for sx in (-1, 1): P.append(box((sx * (W / 2 + .12), .1, 2.6), (.06, .1, 5.4), M['steelD'], .004, 'rail'))
    for z in (.4, 1.7, 3.0, 4.3):
        P.append(box((0, .55, z), (W + .5, .06, .06), M['paint'], .004, 'tie'))
    # power pack: tank, pump motor, valve block, hoses
    px, py = W / 2 + 1.0, .5
    P.append(box((px, py, .45), (.95, .7, .7), M['paint'], .02, 'tank'))
    P.append(box((px, py - .36, .5), (.7, .01, .3), M['orange'], 0, 'label'))
    P.append(cyl((px - .15, py, .95), .2, .6, M['slate'], (0, math.pi / 2, 0), 48, 'pump'))
    P.append(box((px - .55, py, .95), (.2, .3, .3), M['brass'], .01, 'valve'))
    for k in range(10): P.append(torus((px - .15 + (k - 4.5) * .05, py, .95), .205, .008, M['steelD'], (0, math.pi / 2, 0)))
    for pts in (((px - .55, py, .95), (px - .9, py, .6), (.45, .35, .18)), ((px - .55, py + .1, 1.0), (px - 1.1, py + .1, 1.2), (.25, .3, 2.0))):
        a = Vector(pts[0]); b = Vector(pts[1]); c = Vector(pts[2])
        cu = bpy.data.curves.new('hose', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .03; cu.bevel_resolution = 4
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        for i, p in enumerate((a, (a + c) / 2 + Vector((0, 0, -.2)), c)): sp.bezier_points[i].co = p; sp.bezier_points[i].handle_left_type = sp.bezier_points[i].handle_right_type = 'AUTO'
        o = bpy.data.objects.new('hose', cu); S_link(o); cu.materials.append(M['hose']); P.append(o)
    parent(P, R); return R

def cop_panel(M, loc=(0, 0, 1.0)):
    R = empty('cop'); P = []
    P.append(box((0, 0, 0), (.32, .03, 1.0), M['inox'], .012, 'plate'))
    P.append(box((0, -.016, .35), (.24, .006, .16), M['black'], .008, 'screen'))
    P.append(text('12', (0, -.02, .35), .095, M['digit'], .004, (math.pi / 2, 0, 0)))
    for i in range(-1, 2): P.append(box((i * .08, -.02, .35), (.03, .003, .02), M['digit'], 0))
    labels = ['G', '1', '2', '3', '4', '5', '6', '7', '8', '9']
    k = 0
    for i in range(5):
        for j in range(2):
            x = (j - .5) * .11; z = .12 - i * .1
            P.append(torus((x, -.022, z), .027, .0045, M['brassS'], (math.pi / 2, 0, 0)))
            P.append(cyl((x, -.019, z), .024, .008, M['inox'], (math.pi / 2, 0, 0), 48))
            P.append(text(labels[k], (x, -.0245, z - .01), .026, M['black'], .002, (math.pi / 2, 0, 0))); k += 1
    P.append(box((0, -.018, -.38), (.14, .004, .06), M['red'], .004, 'alarm'))
    P.append(torus((-.07, -.022, -.30), .026, .005, M['orange'], (math.pi / 2, 0, 0)))
    parent(P, R); R.location = loc; return R

def tower(M):
    random.seed(3); R = empty('tower'); P = []
    P.append(box((0, 0, 7), (8, 6, 14), M['wall'], .02, 'mass'))
    P.append(box((0, -3.02, 7), (8.1, .06, 14.2), M['slate'], 0, 'face'))
    # window grid
    wm = mat('win', (.05, .06, .08), .05, .3)
    ww = mat('winL', (1, .8, .5), .4, emit=(1, .7, .35), es=3.5)
    for r in range(8):
        for c in range(6):
            m = ww if random.random() < .45 else wm
            P.append(box((-3.0 + c * 1.2, -3.06, 1.7 + r * 1.55), (.85, .05, 1.05), m, 0, 'win'))
    # balconies
    for r in range(1, 8):
        P.append(box((0, -3.4, 1.0 + r * 1.55), (7.6, .8, .08), M['conc'], 0, 'balc'))
    # glass lift tower
    P.append(box((5.2, -3.0, 7.4), (1.8, 1.8, 14.8), M['glassT'], .01, 'shaftglass'))
    for dx in (-1, 1):
        for dy in (-1, 1): P.append(box((5.2 + dx * .9, -3.0 + dy * .9, 7.4), (.08, .08, 14.8), M['steelD'], 0, 'shaftpost'))
    for z in range(1, 15, 2): P.append(box((5.2, -3.0, z), (1.9, 1.9, .06), M['steelD'], 0, 'shaftband'))
    P.append(box((5.2, -3.0, 5.5), (1.2, 1.2, 1.9), M['warm'], .02, 'cabinlit'))
    P.append(box((5.2, -3.0, 5.5), (1.3, 1.3, .1), M['brass'], 0)); P.append(box((5.2, -3.0, 6.45), (1.3, 1.3, .1), M['brass'], 0))
    P.append(box((5.2, -3.0, 14.9), (2.0, 2.0, .35), M['orange'], .02, 'crown'))
    P.append(box((0, -3.1, .55), (8.2, 1.4, 1.1), M['stone'], .02, 'lobby'))
    parent(P, R); return R
