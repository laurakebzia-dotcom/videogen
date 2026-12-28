import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi

OUT=os.path.abspath("output")
FRAMES=os.path.join(OUT,"frames")
os.makedirs(FRAMES,exist_ok=True)

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
try: scene.eevee.taa_render_samples=8
except Exception: pass
scene.render.resolution_x=540
scene.render.resolution_y=960
scene.render.resolution_percentage=100
scene.render.fps=30
scene.frame_start=int(os.environ.get("START_FRAME","1"))
scene.frame_end=int(os.environ.get("END_FRAME","1200"))
if scene.frame_start < 1 or scene.frame_end > 1200 or scene.frame_start > scene.frame_end:
    raise ValueError("Invalid START_FRAME / END_FRAME range")
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.world.color=(0.035,0.045,0.07)

def material(name,color,metal=0,rough=.55, emission=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    if emission:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=emission
    return m

def assign(o,m):
    o.data.materials.append(m); return o

def bevel_cube(name,loc,scale,ma,bevel=.08):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    assign(o,ma)
    if bevel:
        b=o.modifiers.new('Soft bevel','BEVEL'); b.width=bevel; b.segments=3
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

def sphere(name,loc,scale,ma):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; assign(o,ma)
    bpy.ops.object.shade_smooth(); return o

def rod(name,a,b,r,ma):
    mid=(Vector(a)+Vector(b))/2; vec=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=vec.length, location=mid)
    o=bpy.context.object; o.name=name
    o.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
    assign(o,ma); bevel=o.modifiers.new('Rounded ends','BEVEL'); bevel.width=r*.45; bevel.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

# Palette
ink=material('Graphite black',(0.018,.025,.04),rough=.32)
white=material('Porcelain white',(.92,.94,.96),rough=.3)
blue=material('Employee blue',(.035,.22,.62),rough=.38)
navy=material('Boss midnight suit',(.035,.055,.12),rough=.32)
red=material('Boss red tie',(.78,.035,.045),rough=.3)
skin=material('Warm face',(.96,.68,.48),rough=.45)
gold=material('Warm gold',(.95,.55,.12),metal=.55,rough=.25)
wood=material('Desk walnut',(.22,.095,.045),rough=.35)
floor_mat=material('Office floor',(.075,.095,.13),rough=.65)
wall=material('Office wall',(.12,.16,.23),rough=.8)
glass=material('Window glass',(.025,.12,.2),metal=.2,rough=.18)
glow=material('City lights',(.95,.48,.12),emission=1.8)

# Office set
bevel_cube('Floor',(0,1,-.18),(15,19,.35),floor_mat,.05)
bevel_cube('Back wall',(0,4,4),(15,.3,8),wall,.05)
bevel_cube('Panoramic window',(0,3.78,4.5),(10,.08,4.6),glass,.03)
for x in [-5,-2.5,0,2.5,5]:
    bevel_cube('Window mullion',(x,3.68,4.5),(.07,.12,4.7),ink,.01)
for z in [2.2,6.8]:
    bevel_cube('Window crossbar',(0,3.68,z),(10,.12,.07),ink,.01)
# distant lit buildings visible through window
for i,x in enumerate([-4.5,-3.3,-1.4,1.1,2.8,4.3]):
    h=1.1+(i%3)*.65
    b=bevel_cube('Distant city tower',(x,3.95,1.0+h/2),(.65,.25,h),navy,.02)
    for j in range(2):
        sphere('Distant window light',(x-.15+j*.3,3.79,1.15+h*.55),(.035,.025,.05),glow)

# Desk, monitor, papers, chair
bevel_cube('Executive desk',(0,-.25,1.55),(5.5,1.5,.22),wood,.1)
for x in [-2.25,2.25]:
    bevel_cube('Desk leg',(x,-.25,.78),(.16,.16,1.5),ink,.04)
bevel_cube('Monitor body',(0,.25,2.55),(1.65,.16,1.05),ink,.08)
bevel_cube('Monitor screen',(0,.15,2.57),(1.48,.035,.86),glass,.02)
bevel_cube('Monitor stand',(0,.27,1.95),(.15,.18,.3),ink,.025)
for i in range(3):
    bevel_cube('Paper stack',(-1.55+i*.18,-.35,1.7+i*.025),(.8,.55,.035),white,.015)
# overhead lights
for x in [-4,0,4]:
    bpy.ops.object.light_add(type='AREA',location=(x,-1,8))
    l=bpy.context.object; l.data.energy=900; l.data.shape='DISK'; l.data.size=5

# Camera portrait
bpy.ops.object.camera_add(location=(0,-15,6.1))
cam=bpy.context.object; scene.camera=cam
cam.rotation_euler=(Vector((0,0,2.7))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=48

# Build characters from 3D primitives grouped under a root empty.
def make_character(name,x,y,shirt_mat,tie=False):
    root=bpy.data.objects.new(name+' root',None); scene.collection.objects.link(root)
    parts=[]
    def keep(o):
        parts.append(o); o.parent=root; return o
    # head and face facing camera (-Y)
    keep(sphere(name+' round head',(x,y,3.35),(.48,.43,.5),white))
    keep(sphere(name+' left eye',(x-.16,y-.405,3.42),(.055,.035,.075),ink))
    keep(sphere(name+' right eye',(x+.16,y-.405,3.42),(.055,.035,.075),ink))
    # expressive brows
    keep(rod(name+' left brow',(x-.25,y-.43,3.57),(x-.08,y-.44,3.6),.035,ink))
    keep(rod(name+' right brow',(x+.08,y-.44,3.6),(x+.25,y-.43,3.57),.035,ink))
    # mouth
    keep(rod(name+' mouth',(x-.10,y-.445,3.19),(x+.10,y-.445,3.19),.025,ink))
    # torso and neck
    keep(sphere(name+' torso',(x,y,2.35),(.43,.3,.72),shirt_mat))
    keep(rod(name+' neck',(x,y,2.92),(x,y,3.0),.13,skin))
    if tie:
        keep(rod(name+' tie',(x,y-.31,2.82),(x,y-.32,2.15),.065,red))
        keep(sphere(name+' tie knot',(x,y-.32,2.79),(.09,.06,.09),red))
    # arms, hands, legs, shoes
    for side in [-1,1]:
        keep(rod(name+' upper arm',(x+side*.34,y,2.72),(x+side*.62,y,2.28),.105,shirt_mat))
        keep(sphere(name+' hand',(x+side*.64,y-.02,2.18),(.13,.13,.14),white))
        keep(rod(name+' leg',(x+side*.18,y,1.72),(x+side*.2,y,.48),.12,ink))
        keep(sphere(name+' shoe',(x+side*.2,y-.13,.3),(.22,.34,.13),ink))
    return root,parts

employee,emp_parts=make_character('Employee',-1.55,-1.1,blue,False)
boss,boss_parts=make_character('Boss',1.55,-.8,navy,True)

# Props: office chair behind boss; coffee mug; clock
bevel_cube('Chair back',(1.55,.1,2.25),(.95,.35,1.35),navy,.18)
bevel_cube('Coffee mug',(2.2,-.35,1.82),(.22,.22,.28),white,.08)
# wall clock
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.42,depth=.08,location=(5.3,3.55,7.0),rotation=(pi/2,0,0))
clock=bpy.context.object; assign(clock,white)
rod('Clock hand long',(5.3,3.48,7),(5.3,3.48,7.27),.025,ink)
rod('Clock hand short',(5.3,3.47,7),(5.48,3.47,7),.03,ink)

# Character animation: root movements + gentle bob/lean. All scenes play in one continuous office.
def keyloc(obj,frame,loc):
    obj.location=loc; obj.keyframe_insert(data_path='location',frame=frame)
def keyrot(obj,frame,rot):
    obj.rotation_euler=rot; obj.keyframe_insert(data_path='rotation_euler',frame=frame)

# Employee slumps over work, rises, confronts boss, then leaves.
for f,zrot in [(1,0),(150,0),(300,.10),(450,.14),(600,.03),(750,-.08),(900,0),(1050,0),(1200,0)]:
    keyrot(employee,f,(0,0,zrot))
for f,loc in [(1,(-1.55,-1.1,0)),(300,(-1.55,-1.1,-.08)),(600,(-1.3,-1.1,0)),(900,(-.6,-1.1,0)),(1050,(-.3,-1.1,0)),(1200,(-4.5,-1.1,0))]:
    keyloc(employee,f,loc)
# Boss gestures with subtle body turns
for f,rot in [(1,(0,0,0)),(150,(0,0,0)),(300,(0,0,-.12)),(450,(0,0,.10)),(600,(0,0,0)),(900,(0,0,0)),(1200,(0,0,0))]:
    keyrot(boss,f,rot)
# animate boss arms as gestures
for o in boss_parts:
    if 'upper arm' in o.name:
        side=-1 if 'upper arm' in o.name and 'Boss' in o.name else 1
        o.rotation_euler[1]=-.0
        o.keyframe_insert(data_path='rotation_euler',frame=1)
        o.rotation_euler[1]=.5 if o.location.x>1.55 else -.5
        o.keyframe_insert(data_path='rotation_euler',frame=300)
        o.rotation_euler[1]=0
        o.keyframe_insert(data_path='rotation_euler',frame=600)

# Employee hands/arms move from typing to hanging at sides; animate limb rotations
for o in emp_parts:
    if 'upper arm' in o.name:
        o.keyframe_insert(data_path='rotation_euler',frame=1)
        o.rotation_euler[1]=.35 if o.location.x < -1.55 else -.35
        o.keyframe_insert(data_path='rotation_euler',frame=450)
        o.rotation_euler[1]=-.2
        o.keyframe_insert(data_path='rotation_euler',frame=900)

# Camera subtle push-in, then pull back to follow exit
cam.keyframe_insert(data_path='location',frame=1)
cam.location=(0,-13.8,5.8); cam.keyframe_insert(data_path='location',frame=600)
cam.location=(-1.2,-14.2,5.8); cam.keyframe_insert(data_path='location',frame=1200)
cam.data.lens=48; cam.data.keyframe_insert(data_path='lens',frame=1)
cam.data.lens=52; cam.data.keyframe_insert(data_path='lens',frame=600)
cam.data.lens=46; cam.data.keyframe_insert(data_path='lens',frame=1200)

# Soft cinematic lighting and ambient occlusion
scene.render.image_settings.file_format='PNG'
scene.render.filepath=os.path.join(FRAMES,'frame_')
scene.frame_set(1)
# Render all 1200 frames; workflow encodes H.264 MP4.
bpy.ops.render.render(animation=True)
