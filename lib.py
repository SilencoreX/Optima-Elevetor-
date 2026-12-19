"""Optima web3d library: helpers + part builders (Blender 5.x, bpy module)."""
import bpy, math, os, sys, random
from mathutils import Vector
S = None
def fresh(W=1000, H=1000, samples=48, exposure=0.0):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = 'CYCLES'; c = S.cycles
    c.device = 'CPU'; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 8
    c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 8
    S.render.use_persistent_data = True
    S.render.resolution_x, S.render.resolution_y = W, H
    S.render.film_transparent = False
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = exposure
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .016, .026, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    return S

def mat(name, col, rough=.5, metal=0, emit=None, es=0, trans=0, alpha=1, vein=None, scale=2, bump=0, aniso=0, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if trans: b.inputs['Transmission Weight'].default_value = trans; b.inputs['IOR'].default_value = 1.45
    if alpha < 1: b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    if aniso: b.inputs['Anisotropic'].default_value = aniso
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .05
    if vein:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8; n.inputs['Distortion'].default_value = 2.2
        r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        e[0].position = .40; e[0].color = (*vein, 1); e[1].position = .56; e[1].color = (*col, 1)
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
            nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m

def stripes(name, c1, c2, scale=18, rough=.45, metal=0):
    """hazard stripes (diagonal) material"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'; wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 0
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'
    r.color_ramp.elements[0].position = 0; r.color_ramp.elements[0].color = (*c1, 1)
    r.color_ramp.elements[1].position = .5; r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    return m

def mats(rt=False):
    """shared palette; rt=True -> real-time friendly (no transmission)"""
    M = {}
    M['brass'] = mat('brass', (.78, .56, .24), .22, 1)
    M['brassS'] = mat('brassS', (.85, .64, .32), .1, 1)
    M['steel'] = mat('steel', (.62, .63, .65), .26, 1, aniso=.6)
    M['steelD'] = mat('steelD', (.30, .31, .33), .35, 1)
    M['inox'] = mat('inox', (.72, .73, .75), .18, 1, aniso=.7)
    M['iron'] = mat('iron', (.055, .062, .072), .38, .85)
    M['paint'] = mat('paint', (.05, .06, .085), .3, .35)
    M['slate'] = mat('slate', (.20, .24, .30), .32, .2)          # brand slate
    M['orange'] = mat('orange', (.95, .36, .02), .28, 0, coat=.6)
    M['orangeE'] = mat('orangeE', (1, .45, .08), .4, emit=(1, .42, .06), es=6)
    M['black'] = mat('black', (.012, .012, .014), .3)
    M['rubber'] = mat('rubber', (.02, .02, .022), .8)
    M['white'] = mat('white', (.9, .9, .88), .5)
    M['ceil'] = mat('ceil', (.95, .94, .9), .6, emit=(1, .9, .72), es=2.2)
    M['led'] = mat('led', (1, .9, .7), .5, emit=(1, .86, .6), es=14)
    M['warm'] = mat('warm', (1, .82, .52), .5, emit=(1, .78, .46), es=5)
    M['digit'] = mat('digit', (1, .55, .12), .5, emit=(1, .5, .1), es=14)
    M['marble'] = mat('marble', (.80, .77, .72), .06, vein=(.50, .45, .38), scale=.8, coat=.5)
    M['stone'] = mat('stone', (.07, .075, .085), .18, vein=(.03, .03, .035), scale=3, coat=.4)
    M['wall'] = mat('wall', (.10, .115, .14), .55, vein=(.075, .088, .11), scale=7, bump=.05)
    M['wood'] = mat('wood', (.21, .115, .05), .3, vein=(.08, .04, .018), scale=3.5, coat=.3)
    M['conc'] = mat('conc', (.18, .18, .185), .85, vein=(.14, .14, .145), scale=5, bump=.12)
    M['check'] = mat('check', (.5, .52, .54), .35, 1, vein=(.35, .36, .38), scale=40, bump=.6)
    M['yellow'] = mat('yellow', (.9, .6, .02), .4)
    M['haz'] = stripes('haz', (.02, .02, .02), (.95, .62, .02), 14)
    M['red'] = mat('red', (.5, .03, .02), .3, .1)
    M['green'] = mat('green', (.05, .5, .22), .3, emit=(.05, .8, .3), es=3)
    M['rope'] = mat('rope', (.70, .71, .74), .2, 1)
    M['oil'] = mat('oil', (.08, .05, .02), .25, .6)
    M['hose'] = mat('hose', (.03, .03, .035), .5)
    if rt:
        M['glass'] = mat('glass', (.75, .85, .88), .03, alpha=.16)
        M['glassT'] = mat('glassT', (.5, .6, .65), .03, alpha=.32)
    else:
        M['glass'] = mat('glass', (.95, .97, .97), .02, trans=1)
        M['glassT'] = mat('glassT', (.7, .85, .9), .02, trans=1)
    return M

def link(o):
    if o.name not in S.collection.objects: S.collection.objects.link(o)
    return o
def box(loc, size, m, bev=.006, name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(size) / 3); b.segments = 3; b.limit_method = 'ANGLE'
    o.data.materials.append(m); return o
def cyl(loc, r, d, m, rot=(0, 0, 0), v=48, name='cyl', bev=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_auto_smooth()
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3
    o.data.materials.append(m); return o
def torus(loc, R, r, m, rot=(0, 0, 0), name='torus'):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=16, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def sphere(loc, r, m, name='sph'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24); o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def lathe(prof, loc, m, steps=96, name='lathe', axis='y'):
    me = bpy.data.meshes.new(name); v = []; f = []; n = len(prof)
    for i in range(steps):
        t = 2 * math.pi * i / steps
        for r, y in prof: v.append((r * math.cos(t), y, r * math.sin(t)))
    for i in range(steps):
        for j in range(n - 1):
            p = i * n + j; q = ((i + 1) % steps) * n + j; f.append((p, q, q + 1, p + 1))
    me.from_pydata(v, [], f); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35))
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.location = loc; me.materials.append(m); return o
def hexbolt(loc, r=.03, m=None, rot=(math.pi / 2, 0, 0), d=.03):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r, depth=d, location=loc, rotation=rot); o = bpy.context.object; o.data.materials.append(m); return o
def text(s, loc, size, m, ext=.01, rot=(math.pi / 2, 0, 0), font=None, align='CENTER', space=1.0):
    cu = bpy.data.curves.new(s, 'FONT'); cu.body = s; cu.size = size; cu.extrude = ext; cu.bevel_depth = ext * .15
    cu.align_x = align; cu.space_character = space
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(s, cu); S.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.data.materials.append(m); return o
def empty(name, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); S.collection.objects.link(o); o.location = loc; return o
def parent(objs, p):
    bpy.context.view_layer.update()
    for o in objs:
        if o is None: continue
        o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()
def area(loc, size, power, col=(1, .93, .8), target=None, shape='RECTANGLE', sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = shape; l.size = size
    if sy: l.size_y = sy
    l.energy = power; l.color = col
    o = bpy.data.objects.new('a', l); S.collection.objects.link(o); o.location = loc
    if target is not None: aim(o, target)
    return o
def aim(o, tgt):
    d = Vector(tgt) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
def camera(loc, tgt, lens=50, dof=None, fstop=4.0, shift=(0, 0)):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_fit = 'VERTICAL' if S.render.resolution_y > S.render.resolution_x else 'AUTO'
    cd.shift_x, cd.shift_y = shift
    o = bpy.data.objects.new('cam', cd); S.collection.objects.link(o); o.location = loc; aim(o, tgt)
    S.camera = o
    if dof: cd.dof.use_dof = True; cd.dof.focus_distance = dof; cd.dof.aperture_fstop = fstop
    return o
def studio(floor=True, key=1.0, rim=1.0, tint=(1, .45, .12)):
    """dark graphite studio: glossy floor, soft key, orange rim, cool fill"""
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); f = bpy.context.object; f.name = 'floor'
        f.data.materials.append(mat('floor', (.025, .028, .035), .14, .3, coat=.6))
    area((-3.0, -4.2, 4.2), 3.2, 1100 * key, (1, .96, .9), (0, 0, 1.0))
    area((4.6, -1.5, 2.4), 1.0, 380 * rim, tint, (0, 0, 1.0), sy=4.0)
    area((-4.6, 1.5, 2.6), 1.0, 520 * rim, (.7, .82, 1), (0, 0, 1.0), sy=4.0)
    area((0, 3.5, 5.0), 3.0, 420 * key, (1, .93, .85), (0, 0, 1.0))
    area((0, -5.5, .8), 5.0, 160 * key, (1, .95, .9), (0, 0, 1.2))
def render(path, fmt='PNG'):
    S.render.image_settings.file_format = fmt
    if fmt == 'JPEG': S.render.image_settings.quality = 94
    S.render.filepath = path; bpy.ops.render.render(write_still=True)
