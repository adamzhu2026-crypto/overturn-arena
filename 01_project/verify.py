"""Verify the native OVERTURN timeline. Blender 4.5.18 LTS, no add-ons."""
import bpy, os, sys, json, math, hashlib, csv, struct
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
root=Path(bpy.data.filepath).resolve().parents[1]
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
alter=argv[0] if len(argv)==1 and argv[0].startswith('test-') else ''
def ok(b,m):
    if not b:raise RuntimeError(m)
    print('PASS',m,flush=True)
if alter=='test-fx':bpy.data.objects['WAVE_0'].animation_data_clear()
if alter=='test-fall':bpy.data.objects['ARGON . head'].location.x+=.37
if alter=='test-cut':s.timeline_markers.remove(s.timeline_markers[1])
if alter=='test-format':s.render.image_settings.color_depth='8'
if alter=='test-short':s.frame_end=472
if alter=='test-hit':bpy.data.objects['ARGON . grip.L'].location.z+=.065
ok(s.name.startswith('OVERTURN') and bpy.app.version[:2]==(4,5) and s.frame_start==1 and s.frame_end==720 and s.render.fps==24 and s.render.fps_base==1 and s.unit_settings.system=='METRIC' and s.unit_settings.scale_length==1,'01 timeline and units')
im=s.render.image_settings
print('SETTINGS',im.file_format,im.color_depth,im.color_mode,s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,s.render.engine,s.eevee.taa_render_samples,s.view_settings.view_transform,s.render.filepath,flush=True)
ok(im.file_format=='PNG' and im.color_depth=='16' and im.color_mode=='RGB' and (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1280,720,100) and s.render.engine=='BLENDER_EEVEE_NEXT' and s.eevee.taa_render_samples==8 and s.view_settings.view_transform=='Standard' and s.render.filepath.replace(chr(92),"/")=='//../04_render/SH01/####','02 RGB16 and EEVEE settings')
ok(not bpy.data.libraries and not list(bpy.utils.blend_paths(absolute=False,packed=False)) and not any(a.animation_data and len(a.animation_data.drivers) for a in s.objects) and not any(z.type in {'CLOTH','SOFT_BODY','FLUID','NODES','DYNAMIC_PAINT'} for o in s.objects for z in o.modifiers) and not s.rigidbody_world,'03 self contained and keyed')
shots=list(csv.DictReader((root/'shotlist.csv').open(encoding='utf8')))
markers=sorted(s.timeline_markers,key=lambda m:m.frame)
ok(len(shots)==len(markers)==12 and len(bpy.data.cameras)==12 and all(m.frame==i*60+1 and m.camera and m.camera.name==r['camera'] and m.name.startswith(r['shot']) and int(r['frame_in'])==m.frame and int(r['frame_out'])==m.frame+59 and m.camera.animation_data for i,(m,r) in enumerate(zip(markers,shots))),'04 bound cameras vs shotlist')
def byname(n):return s.objects[n]

from mathutils import Matrix
import numpy as np

tags=['FLINT','ARGON']
arms=[byname('RIG_'+t)for t in tags]
ok(len(bpy.data.armatures)==2 and all(len(o.pose.bones)==15 and o.animation_data and sum(1 for b in o.pose.bones if b.parent)==14 and sum(1 for q in s.objects if q.parent==o and q.parent_type=='BONE' and q.children)==15 for o in arms),'05 two linked 15-bone rigs')
jaws=[o for o in s.objects if o.name.startswith('JAW_')]
waves=[o for o in s.objects if o.name.startswith('WAVE_')]
sparks=[o for o in s.objects if o.name.startswith('EMBER_')]
flashes=[o for o in s.objects if o.name.startswith('FLASH_')]
ok([len(k)for k in [jaws,waves,sparks,flashes]]==[4,3,118,10] and all(o.animation_data for o in jaws+waves+sparks+flashes),'06 four mechanical locks, three waves, 118 sparks and ten impact cores')
def matrix(t,n):return byname(t+' . '+n).matrix_world
def xyz(t,n):return matrix(t,n).translation.copy()
def pad(t,n):return matrix(t,n)@Vector((.096,0,0))
def vertices(o):
    v=np.zeros(3*len(o.data.vertices),dtype=np.float32);o.data.vertices.foreach_get('co',v)
    return np.c_[v.reshape((-1,3)),np.ones(len(v)//3)].T
verts=[(o,vertices(o))for o in s.objects if o.type=='MESH'and o.name.startswith(('FLINT / ','ARGON / '))]
def low():
    return min((float((np.asarray(o.matrix_world)[2]@v).min()),o.name)for o,v in verts)
def diff(a,b):return (a-b).length
gaps=[];track={};steps=[];floor=[];head=[];hands=[];projection=[];ends=[];turn=[];fx=[];high=[];vis=[]
spans=[('.R','.L',113,262),('.L','.R',140,295),('.R','.L',353,533),('.L','.R',370,548)]
deps=bpy.context.evaluated_depsgraph_get()
for f in range(1,721):
    s.frame_set(f)
    cam=s.camera
    assert cam.name==shots[(f-1)//60]['camera']
    mat=cam.matrix_world
    eye=mat.translation
    if f%60 in (1,0):ends.append(eye.copy())
    if f%60!=1:turn.append((math.degrees(lastcam.rotation_difference(mat.to_quaternion()).angle),f))
    lastcam=mat.to_quaternion()
    track[f]=[xyz(t,'hips')for t in tags]+[xyz(t,'head')for t in tags]
    if f>1:steps.extend((diff(p,q),f)for p,q in zip(track[f],track[f-1]))
    head.append((diff(*track[f][2:]),f))
    floor.append((*low(),f))
    for t in tags:
        h=xyz(t,'head')
        p=world_to_camera_view(s,cam,h)
        projection.append((min(p.x,p.y,1-p.x,1-p.y)if p.z>0 else -1,f,t))
        target=h-eye;hit,x,n,face,obj,transform=s.ray_cast(deps,eye,target.normalized(),distance=target.length+.04)
        if not hit or not obj.name.startswith(t+' / '):vis.append((f,t,obj.name if hit else '-'))
    for i,(x,y,a,b)in enumerate(spans):
        if a<=f<=b:
            d=diff(pad(tags[0],'grip'+x),pad(tags[1],'grip'+y))
            gaps.append((d,f,i))
            hands.append((byname('JAW_FLINT'+x).scale.x,byname('JAW_ARGON'+y).scale.x))
    if 587<=f<=631:fx.append((byname('WAVE_1').scale.x,f))
    if f in (1,90,260,310,360,465,513,540,560,580,591,611,650,677,720):
        high.append((f,tuple(round(x.z,4)for x in track[f])))
print('META',len(bpy.data.objects),len(bpy.data.meshes),len(bpy.data.materials),len(bpy.data.actions),flush=True)
print('CAMERA',min(projection),max(turn),len(vis),vis[:6],flush=True)
print('EDGES',[min(x for x in projection if i*60<x[1]<=(i+1)*60)for i in range(12)],flush=True)
print('FLOOR',min(floor),sorted(floor)[:3],'MOVES',max(steps),'SPACE',min(head),flush=True)
print('GRIP',len(gaps),max(gaps),min(hands),min(fx),max(fx),flush=True)
print('HEIGHT',high,flush=True)
ok(len(gaps)==666 and max(gaps)[0]<.00004 and min(min(t) for t in hands)>.995,'07 666 paired contacts during two grapple sequences')
ok(track[540][1].z>.72 and track[540][3].z>1.34 and max(track[f][1].z for f in range(630,721))<.2 and max(track[f][3].z for f in range(630,721))<.23 and min(track[f][2].z for f in range(630,721))>1.32 and (track[720][3]-track[720][1]).xy.length>.63,'08 ARGON falls and stays down, FLINT stands')
ok(min(head)[0]>.44 and min(floor)[0]>0 and max(steps)[0]<.18,'09 armour vertices clear the mat and heads stay apart')
ok(min(projection)[0]>.013 and max(turn)[0]<6 and len(vis)==0 and all(diff(ends[j],ends[j+1])>.32 for j in range(0,24,2)),'10 heads framed and twelve camera moves')
ok(diff(*track[1][:2])>4 and diff(*track[149][:2])<1.12 and diff(*track[310][:2])>1.5 and diff(*track[467][:2])<1.1 and diff(*track[720][:2])>1.98 and max(fx)[0]-min(fx)[0]>2.1,'11 close, break, re-engage, release and shock wave')
if argv==['images']:
    images=sorted((root/'04_render').glob('SH*/*.png'))
    ok(len(images)==720 and all(p.relative_to(root).as_posix()=='04_render/SH%02d/%04d.png'%((i-1)//60+1,i) and p.open('rb').read(26)==b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR'+struct.pack('>IIBB',1280,720,16,2)for i,p in enumerate(images,1)),'12 720 numbered RGB16 PNG frames')
s.frame_set(1)
print('VERIFIED OVERTURN')
