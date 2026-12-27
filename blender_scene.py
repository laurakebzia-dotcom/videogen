import bpy, math, os
from mathutils import Vector
from math import sin, cos, pi
OUT=os.path.abspath("output")
os.makedirs(OUT,exist_ok=True)
# Reset
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.cameras,bpy.data.lights):
    pass
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
try:\n    scene.eevee.taa_render_samples=16\nexcept Exception:\n    pass
scene.render.resolution_x=540; scene.render.resolution_y=960; scene.render.resolution_percentage=100
scene.render.fps=60; scene.frame_start=1; scene.frame_end=2400
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.world.color=(0.08,0.12,0.18)
scene.view_settings.view_transform='AgX'
def mat(name,color,metal=0,rough=.7):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*color,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
 return m
sand=mat('warm sand',(0.72,.55,.34)); sea=mat('deep turquoise',(.025,.24,.38),.15,.25); foam=mat('sea foam',(.55,.83,.84)); grass=mat('hills green',(.12,.29,.18)); concrete=mat('warm concrete',(.65,.62,.53)); blue=mat('window blue',(.06,.25,.38),.1,.25); roof=mat('terracotta',(.42,.16,.10)); skin=mat('skin',(.72,.43,.28)); shirt=mat('teal shirt',(.03,.35,.39)); dark=mat('charcoal',(.055,.07,.09)); rescue=mat('rescue orange',(.95,.28,.035)); white=mat('white',(.88,.88,.8))
def assign(o,m): o.data.materials.append(m); return o
def cube(name,loc,scale,ma,bev=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); assign(o,ma)
 if bev:
  mod=o.modifiers.new('soft rounded edges','BEVEL'); mod.width=bev; mod.segments=2
  o.modifiers.new('weighted corner normals','WEIGHTED_NORMAL')
 return o
def uv(name,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,radius=1,location=loc); o=bpy.context.object; o.name=name; o.scale=scale; assign(o,ma); bpy.ops.object.shade_smooth(); return o
def cone(name,loc,r1,r2,depth,ma):
 bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=r1,radius2=r2,depth=depth,location=loc); o=bpy.context.object; o.name=name; assign(o,ma); return o
def keyloc(o,frame,loc):
 o.location=loc; o.keyframe_insert(data_path='location',frame=frame)
# lighting
bpy.ops.object.light_add(type='AREA',location=(0,-8,13)); key=bpy.context.object; key.data.energy=1700; key.data.shape='DISK'; key.data.size=9
bpy.ops.object.light_add(type='AREA',location=(8,4,8)); fill=bpy.context.object; fill.data.energy=900; fill.data.color=(.45,.68,1); fill.data.size=8
# camera portrait composition
bpy.ops.object.camera_add(location=(0,-17,11)); cam=bpy.context.object; scene.camera=cam
def point(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
point(cam,(0,0,2.2)); cam.data.lens=42
cam.keyframe_insert(data_path='location',frame=1); cam.keyframe_insert(data_path='rotation_euler',frame=1)
cam.location=(0,-14,9); point(cam,(0,0,2)); cam.keyframe_insert(data_path='location',frame=2400); cam.keyframe_insert(data_path='rotation_euler',frame=2400)
# terrain / bay
cube('coastal land',(0,2,-.45),(22,22,.8),sand,0)
cube('bay water',(0,10,-.05),(22,12,.25),sea,0)
# horizon hills
for x,z,s in [(-8,2,4),(-3,2.8,5),(4,2.5,5),(9,2,4)]:
 uv('rounded green hills',(x,8,z),(s,2.5,s*.8),grass)
# buildings arranged on coast
buildings=[]
for i,x in enumerate([-6,-3,0,3,6]):
 b=cube('Palu coastal building',(x,1,1.35),(1.8,1.6,2.7+(i%3)*.5),concrete,.12); buildings.append(b)
 for zz in [0.65,1.35,2.05]:
  for xx in [-.48,.48]:
   cube('blue glass window',(x+xx,.17,zz),( .42,.08,.42),blue,.025)
 cube('terracotta roof',(x,1,2.85+(i%3)*.5),(2,.12,.18),roof,.04)
# palm trees
for x in [-8,8]:
 cube('palm trunk',(x,0,2),(.22,.22,4),roof,.08)
 for a in range(5):
  ang=a*2*pi/5
  leaf=uv('palm frond',(x+cos(ang)*.8,0,4+sin(ang)*.2),(1.0,.13,.18),grass); leaf.rotation_euler[1]=-.35*sin(ang)
# Character model: stylized rounded body, head, limbs, simple clothing
def person(name,x,y,ma=shirt):
 body=uv(name+' torso',(x,y,1.05),(.42,.28,.65),ma)
 head=uv(name+' head',(x,y-.02,1.95),(.34,.32,.38),skin)
 # hair cap
 uv(name+' hair',(x,y,2.18),(.35,.32,.18),dark)
 for side in [-1,1]:
  uv(name+' eye',(x+side*.12,y-.30,1.99),(.045,.035,.06),white)
  uv(name+' pupil',(x+side*.12,y-.335,1.99),(.02,.018,.03),dark)
  arm=uv(name+' arm',(x+side*.48,y,1.22),(.16,.17,.48),ma); arm.rotation_euler[1]=side*.22
  leg=uv(name+' leg',(x+side*.18,y,0.48),(.17,.18,.48),dark)
 return body,head
people=[]
for i,x in enumerate([-4,-2,0,2,4]):
 people.append(person('Palu resident '+str(i),x,-1,shirt if i%2 else rescue))
# tsunami wave: thick sculpted-looking curved mass approaching from ocean, animate
verts=[]; faces=[]; nx=24; nz=12
for j in range(nz+1):
 z=j/nz*5
 for i in range(nx+1):
  x=(i/nx-.5)*22
  y=8 - .55*sin(i/nx*pi*2) - .12*z
  verts.append((x,y,z))
for j in range(nz):
 for i in range(nx):
  a=j*(nx+1)+i; b=a+1; c=b+nx+1; d=a+nx+1; faces.append((a,b,c,d))
mesh=bpy.data.meshes.new('wave mesh'); mesh.from_pydata(verts,[],faces); mesh.materials.append(sea)
wave=bpy.data.objects.new('towering tsunami wave',mesh); scene.collection.objects.link(wave)
sol=wave.modifiers.new('wave thickness','SOLIDIFY'); sol.thickness=1.2
sub=wave.modifiers.new('smooth wave','SUBSURF'); sub.levels=1
wave.location.y=18; wave.keyframe_insert(data_path='location',frame=901); wave.location.y=4; wave.keyframe_insert(data_path='location',frame=1200)
wave.hide_render=True; wave.keyframe_insert(data_path='hide_render',frame=900); wave.hide_render=False; wave.keyframe_insert(data_path='hide_render',frame=901)
# evacuation path, high ground marker
cube('raised evacuation hill',(0,-5,-.05),(16,5,.7),grass,.2)
for x in [-5,5]:
 cube('safe route marker',(x,-4,1),(.28,.28,2),rescue,.05)
# rescue tent and supplies
cone('relief tent',(0,-4,1.1),2.2,0,2.2,white)
for x in [-1.1,0,1.1]:
 cube('aid supply crate',(x,-2.8,.45),(.8,.7,.8),rescue,.08)
# text overlays in 3D front-facing camera space using emission materials
def text_obj(body,loc,size,ma):
 cu=bpy.data.curves.new('caption','FONT'); cu.body=body; cu.size=size; cu.extrude=.002
 ob=bpy.data.objects.new('caption '+body,cu); scene.collection.objects.link(ob); ob.location=loc; assign(ob,ma); return ob
# captions parented to camera plane, camera faces -Z; place at bottom-ish
captionmat=mat('caption ivory',(1,.92,.72),0,.4)
# camera local coords via parenting
for idx,cap in enumerate(['Palu sebelum bencana','Gempa bumi','Tanda alam: air laut surut','Gelombang tsunami','Evakuasi ke tempat tinggi','Dampak dan bantuan','Relawan menolong warga','Bangkit dan pulih bersama']):
 ob=text_obj(cap,(0,0,-7),.34,captionmat); ob.parent=cam; ob.location=( -2.5,-5.3,-7)
 ob.keyframe_insert(data_path='hide_render',frame=idx*300+1); ob.hide_render=True; ob.keyframe_insert(data_path='hide_render',frame=idx*300)
 ob.hide_render=False; ob.keyframe_insert(data_path='hide_render',frame=idx*300+2)
 ob.hide_render=True; ob.keyframe_insert(data_path='hide_render',frame=(idx+1)*300)
# animate earthquake: sway buildings / people subtly
for b in buildings:
 base=b.rotation_euler.copy()
 b.rotation_euler[1]=-.035; b.keyframe_insert(data_path='rotation_euler',frame=301)
 b.rotation_euler[1]=.035; b.keyframe_insert(data_path='rotation_euler',frame=330)
 b.rotation_euler=base; b.keyframe_insert(data_path='rotation_euler',frame=600)
# scene-specific render
scene.render.filepath=os.path.join(OUT,'frame_')
scene.frame_set(1)
# Use PNG sequence; workflow encodes with ffmpeg
bpy.ops.render.render(animation=True)
