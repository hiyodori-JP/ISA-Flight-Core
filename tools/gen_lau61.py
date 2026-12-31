# Builds LAU-61.fbx, the 19 tube pod of the 2.75 inch rockets, for docs/Rockets.md. Own work, no model of others in it.
# Size from public figures: 1.68 m long, 0.403 m thick. Three LODs, the store datum 0.066 m above its axis.
# blender --background --factory-startup --python tools/gen_lau61.py
import bpy,bmesh,math,os
from mathutils import Vector,Matrix
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'Assets/Weapons/Ammo/LAU-61')
P=.0765;pts=[(0,0)]
for q in range(-2,3):
    for r in range(-2,3):
        if (q,r)!=(0,0) and abs(q+r)<=2:pts.append((P*(q+r/2),P*r*math.sqrt(3)/2))
R=.2016;H=.84;T=.0372
def px(x,y):return Vector((x/1024,1-y/1024))
def build(lod,drop=0):
    n=[48,28,16][lod];m=[16,9,0][lod];bm=bmesh.new();L=bm.loops.layers.uv.new('UVMap')
    def ring(r,y,k,c=(0,0),ph=0):return [bm.verts.new((c[0]+r*math.cos(2*math.pi*i/k+ph),y,c[1]+r*math.sin(2*math.pi*i/k+ph))) for i in range(k)]
    def wall(A,B,uvf,smooth=True,flip=False):
        k=len(A)
        for i in range(k):
            j=(i+1)%k;v=[A[i],A[j],B[j],B[i]];q=[(i,0),(i+1,0),(i+1,1),(i,1)]
            if flip:v=v[::-1];q=q[::-1]
            f=bm.faces.new(v);f.smooth=smooth
            for l,(u,t) in zip(f.loops,q):l[L].uv=uvf(u/k,t)
    body=lambda u,t:px(u*1024,2+t*556)
    fr=ring(R,H,n);re=ring(R,-H,n);wall(fr,re,body)
    lip=lambda u,t:px(720+u*280,600+t*20)
    fi=ring(R-.006,H,n);ri=ring(R-.006,-H,n);wall(fi,fr,lip,False);wall(re,ri,lip,False)
    fp=ring(R-.006,H-.012,n);rp=ring(R-.006,-H+.012,n);wall(fp,fi,lip,False);wall(ri,rp,lip,False)
    disc=lambda co:px(220+co.x/R*214,800-co.z/R*214)
    metal=lambda u,t:px(470+u*220,600+t*150)
    dark=lambda u,t:px(470+u*220,780+t*238)
    def cap(outerv,y,holes,facing):
        es=[bm.edges.get((outerv[i],outerv[(i+1)%len(outerv)])) for i in range(len(outerv))]
        for h in holes:es+=[bm.edges.get((h[i],h[(i+1)%len(h)])) or bm.edges.new((h[i],h[(i+1)%len(h)])) for i in range(len(h))]
        g=bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=es)['geom']
        for f in g:
            if isinstance(f,bmesh.types.BMFace):
                c=f.calc_center_median()
                f.normal_update()
                if f.normal.y*facing<0:f.normal_flip()
                f.smooth=False
                for l in f.loops:l[L].uv=disc(l.vert.co)
    if m:
        hf=[];hr=[]
        for c in pts:
            A=ring(T,H-.012,m,c);B=ring(T,-H+.012,m,c);hf.append(A);hr.append(B)
        cap(fp,H-.012,hf,1);cap(rp,-H+.012,hr,-1)
        for A,B,c in zip(hf,hr,pts):
            Ao=ring(T,H+.004,m,c);Ai=ring(T-.0022,H+.004,m,c);Bo=ring(T,-H-.004,m,c);Bi=ring(T-.0022,-H-.004,m,c)
            wall(Ao,A,metal);wall(Ai,Ao,metal,False);wall(B,Bo,metal);wall(Bo,Bi,metal,False)
            mid=ring(T-.0022,0,m,c)
            wall(mid,Ai,lambda u,t:dark(u,1-t));wall(Bi,mid,lambda u,t:dark(u,t))
    else:
        cap(fp,H-.012,[],1);cap(rp,-H+.012,[],-1)
    def box(a,b):
        v=bmesh.ops.create_cube(bm,size=1)['verts'];a=Vector(a);b=Vector(b)
        for q in v:q.co=(a+b)/2+Vector((q.co.x*(b.x-a.x),q.co.y*(b.y-a.y),q.co.z*(b.z-a.z)))
        fs={f for q in v for f in q.link_faces}
        for f in fs:
            for i,l in enumerate(f.loops):l[L].uv=px(730+(i in(1,2))*240,620+(i in(2,3))*300)
    # hardback with two lugs, 14 inches apart
    box((-.03,-.30,R-.006),(.03,.30,R+.012))
    if lod<2:
        for y in(-.1778,.1778):box((-.011,y-.02,R+.010),(.011,y+.02,R+.034))
        for y in(-.38,.38):
            A=ring(R+.004,y+.02,n);B=ring(R+.004,y-.02,n);A0=ring(R,y+.02,n);B0=ring(R,y-.02,n);wall(A,B,lip);wall(A0,A,lip,False);wall(B,B0,lip,False)
    bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces if not f.is_valid])
    if drop:bmesh.ops.translate(bm,verts=bm.verts,vec=(0,0,drop))
    me=bpy.data.meshes.new('LAU61_LOD%d'%lod);bm.to_mesh(me);bm.free();return me
mat=bpy.data.materials.new('ISA_FC_LAU61');mat.use_nodes=True;nt=mat.node_tree;im=nt.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(OUT+'/Data/LAU-61_BCR.png');im.image.alpha_mode='CHANNEL_PACKED';b=nt.nodes['Principled BSDF'];nt.links.new(im.outputs[0],b.inputs['Base Color']);nt.links.new(im.outputs[1],b.inputs['Roughness'])

for o in list(bpy.data.objects):bpy.data.objects.remove(o)
for lod in range(3):
    me=build(lod,-.066);me.materials.append(mat);o=bpy.data.objects.new('LAU61_LOD%d'%lod,me);bpy.context.scene.collection.objects.link(o);o.select_set(True)
bpy.ops.export_scene.fbx(filepath=OUT+'/LAU-61.fbx',use_selection=True,object_types={'MESH'},bake_anim=False,mesh_smooth_type='FACE')
