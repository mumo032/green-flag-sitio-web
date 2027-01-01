import bpy,math,random,sys,numpy as np
from mathutils import Vector as V, Matrix
T='/tmp/3d/tex/'; S=bpy.context.scene
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S; S=bpy.context.scene; MATS.clear()
MATS={}
def srgb(h): return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<=.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in(1,3,5))+(1,)
def leafmat(n,back=None,rough=.46,trans=.3):
    k=(n,back)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; N.clear()
    ti=N.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(T+n+'.png',check_existing=True); ti.extension='CLIP'; ti.image.alpha_mode='CHANNEL_PACKED'
    th=N.new('ShaderNodeTexImage'); th.image=bpy.data.images.load(T+n+'_h.png',check_existing=True); th.image.colorspace_settings.name='Non-Color'
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.02; L.new(th.outputs[0],bu.inputs['Height'])
    pr=N.new('ShaderNodeBsdfPrincipled'); pr.inputs['Roughness'].default_value=rough; pr.inputs['Specular IOR Level'].default_value=.32; L.new(bu.outputs[0],pr.inputs['Normal'])
    col=ti.outputs[0]
    if back:
        g=N.new('ShaderNodeNewGeometry'); mx=N.new('ShaderNodeMixRGB'); mx.inputs[2].default_value=srgb(back); L.new(g.outputs['Backfacing'],mx.inputs[0]); L.new(col,mx.inputs[1]); col=mx.outputs[0]
    L.new(col,pr.inputs['Base Color'])
    tr=N.new('ShaderNodeBsdfTranslucent'); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.25; hs.inputs['Value'].default_value=1.9; L.new(col,hs.inputs['Color']); L.new(hs.outputs[0],tr.inputs[0])
    a=N.new('ShaderNodeMixShader'); a.inputs[0].default_value=trans; L.new(pr.outputs[0],a.inputs[1]); L.new(tr.outputs[0],a.inputs[2])
    tp=N.new('ShaderNodeBsdfTransparent'); b=N.new('ShaderNodeMixShader'); L.new(ti.outputs[1],b.inputs[0]); L.new(tp.outputs[0],b.inputs[1]); L.new(a.outputs[0],b.inputs[2])
    o=N.new('ShaderNodeOutputMaterial'); L.new(b.outputs[0],o.inputs[0]); MATS[k]=m; return m
def flat(n,c,rough=.5,noise=0,scale=8,bump=0,c2=None):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; p=t.nodes.get('Principled BSDF') or next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=srgb(c); p.inputs['Roughness'].default_value=rough
    if noise or bump:
        z=t.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=scale; z.inputs['Detail'].default_value=8
        if noise:
            r=t.nodes.new('ShaderNodeMixRGB'); r.inputs[1].default_value=srgb(c); r.inputs[2].default_value=srgb(c2 or c); t.links.new(z.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Base Color'])
        if bump:
            b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=.03; t.links.new(z.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],p.inputs['Normal'])
    MATS[n]=m; return m
def mesh(n,vs,fs,uv=None,mat=None):
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); 
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices): l.data[li].uv=uv[vi]
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat)
    o=bpy.data.objects.new(n,me); S.collection.objects.link(o); return o
def leaf(P,d,n,size,mat,ox,oy,aspect,fold=.25,droop=.5,roll=0,wave=.03,seed=0,tw=0,nx=28,ny=36):
    """malla rejilla: (ox,oy)=punto UV del pecíolo; se dobla sobre el nervio, cae hacia la punta y puede venir enrollada"""
    r=random.Random(seed); ph=[r.uniform(0,6.3) for _ in range(4)]
    d=d.normalized(); X=d.cross(n).normalized(); Z=X.cross(d).normalized()
    if tw: R=Matrix.Rotation(tw,3,d); X=R@X; Z=R@Z
    vs=[];uv=[]
    for j in range(ny+1):
        v=j/ny; y=(v-oy)*size
        yy=max(y,0)/size; a=droop*yy*1.6; 
        cy=y if y<0 or droop<1e-3 else size*math.sin(a)/(droop*1.6); cz=0 if y<0 or droop<1e-3 else -size*(1-math.cos(a))/(droop*1.6)
        for i in range(nx+1):
            u=i/nx; x=(u-ox)*size*aspect
            if roll>0:
                k=roll*7/(size*aspect); X_=math.sin(x*k)/k; z=(1-math.cos(x*k))/k
            else: X_=x*math.cos(fold); z=abs(x)*math.sin(fold)*(1-.55*abs(x)/(size*aspect*.5))
            z+=size*wave*(math.sin(u*9+ph[0]+v*4)*abs(u-.5)*2+math.sin(v*8+ph[1])*abs(u-.5)*1.4)*(1-roll)
            vs.append(P+X*X_+d*cy+Z*(cz+z)); uv.append((u,v))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    return mesh('leaf',vs,fs,uv,mat)
def stem(pts,r0,r1,mat):
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=4; c.resolution_u=14
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for i,(b,p) in enumerate(zip(s.bezier_points,pts)): b.co=p; b.handle_left_type=b.handle_right_type='AUTO'; b.radius=r0+(r1-r0)*i/(len(pts)-1)
    c.materials.append(mat); o=bpy.data.objects.new('s',c); S.collection.objects.link(o)
def lathe(prof,mat,seg=96):
    vs=[(r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z) for r,z in prof for i in range(seg)]
    fs=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(prof)-1) for i in range(seg)]
    o=mesh('pot',vs,fs,None,mat); return o
def pot(kind):
    if kind=='terra': m=flat('terra','#B5562E',.72,1,5,.12,'#C56A3F'); pr=[(0,0),(.36,0),(.385,.02),(.50,.80),(.50,.82),(.545,.83),(.56,.85),(.565,1.0),(.55,1.02),(.50,1.02),(.485,1.0),(.47,.80)]
    elif kind=='azul': m=flat('azulp','#1D3E4A',.28,1,60,.05,'#16303A'); pr=[(0,0),(.40,0),(.43,.01)]+[(.44+.135*math.sin(math.pi*(.08+.80*k/24)),.02+.95*k/24) for k in range(25)]+[(.50,.985),(.485,1.0),(.465,.99),(.46,.80)]
    else: m=flat('crema','#EFE5D4',.45,1,70,.06,'#E2D4BD'); pr=[(0,0),(.47,0),(.495,.02),(.50,.05),(.50,.98),(.49,1.0),(.465,1.0),(.455,.98),(.455,.80)]
    lathe(pr,m)
    so=flat('tierra','#2A1C14',.95,1,30,1,'#4A3324'); r=random.Random(2); vs=[(0,0,.9)];fs=[];seg=60;rings=14
    for k in range(1,rings+1):
        for i in range(seg): a=2*math.pi*i/seg; q=.475*k/rings; vs.append((q*math.cos(a),q*math.sin(a),.885+r.uniform(-.012,.018)+.03*(1-k/rings)))
    fs=[(0,1+i,1+(i+1)%seg) for i in range(seg)]+[(1+(k-1)*seg+i,1+k*seg+i,1+k*seg+(i+1)%seg,1+(k-1)*seg+(i+1)%seg) for k in range(1,rings) for i in range(seg)]
    mesh('soil',vs,fs,None,so)
ez=lambda x:(lambda q:q*q*(3-2*q))(max(0,min(1,x)))
def monstera(t=1):
    pot('terra'); st=flat('tallo','#4E7F3E',.4,1,6,0,'#3B6A34')
    # azimut (0=frente, + derecha), alcance, altura, tamaño, textura, inicio, caída
    L=[(-35,.62,1.95,1.10,'m1',.10,.7),(42,.70,2.05,1.12,'m2',.16,.7),(-100,.98,2.35,1.10,'m1',.24,.6),(95,1.02,2.42,1.08,'m1',.30,.6),
       (5,.35,2.62,1.15,'m2',.36,.55),(-65,.72,2.95,1.05,'m2',.43,.5),(62,.70,3.05,1.02,'m1',.49,.5),(170,.45,3.15,1.1,'m1',.2,.4),(-12,.22,3.42,.86,'m3',.56,.45),(-140,.8,2.75,1.05,'m1',.27,.5),(140,.85,2.8,1.05,'m2',.33,.5)]
    for i,(az,re,h,sz,tx,s0,dr) in enumerate(L):
        g=ez((t-s0+.12)/.5) if t<1 else 1
        if g<=.02: continue
        a=math.radians(az); out=V((math.sin(a),-math.cos(a),0)); b=out*.09+V((0,0,.9)); r=random.Random(i)
        tip=out*re+V((0,0,h)); P=b+(tip-b)*(.18+.82*g); P.x*=(.55+.45*g); P.y*=(.55+.45*g)
        mid=b+(P-b)*.5; mid.z+=.16*g; mid-=out*.10*g
        stem([b,mid,P],.022,.014,st)
        side=out if abs(math.sin(a))>.2 else V((.25,-1,0))
        d=(out*(.85*g+.05)+V((side.x*.35,0,0))+V((0,0,1-1.55*g))); n=(V((0,0,.55))+V((0,-1,0))*.95+out*.25)
        leaf(P,d,n,1.27*sz*(.38+.62*g),leafmat(tx),.5,.2,1.04,.22,dr*g,(1-g)*.95,.035,i,r.uniform(-.25,.25)*g)
def suegra(t=1):
    pot('crema'); m=leafmat('s1',None,.38,.06); r=random.Random(4)
    B=[(0,.02,2.9),(-60,.16,2.45),(70,.18,2.6),(-110,.27,2.0),(115,.28,2.15),(180,.2,2.7),(-25,.24,1.75),(30,.28,1.9),(-150,.28,2.3),(150,.3,2.4),(-75,.36,1.35),(80,.37,1.2),(5,.36,1.15)]
    for i,(az,q,h) in enumerate(B):
        a=math.radians(az); out=V((math.sin(a),-math.cos(a),0)); b=out*q+V((0,0,.86)); d=V((0,0,1))+out*(q*.62)+V((r.uniform(-.04,.04),r.uniform(-.04,.04),0))
        n=V((r.uniform(-.55,.55),-1,.1)); leaf(b,d,n,h*.98,m,.5,0,.135*2.9/h*.92,.5,.10,0,.006,i,r.uniform(-.4,.4),14,70)
def calathea(t=1):
    pot('azul'); m=leafmat('c1','#5B2A3E',.36,.16); st=flat('tallo2','#6B4A3A',.45,1,6,0,'#7F6A45')
    L=[(-20,.45,1.62,.92),(35,.55,1.7,.95),(-70,.85,1.72,.95),(80,.88,1.78,.98),(-120,.72,2.15,.98),(125,.75,2.2,.96),(-45,.62,2.2,1.0),(50,.58,2.3,1.0),(0,.32,2.05,1.0),(-10,.28,2.62,1.0),(170,.3,2.75,1.0),(-90,.55,2.62,.92),(95,.52,2.66,.92)]
    for i,(az,re,h,sz) in enumerate(L):
        a=math.radians(az); out=V((math.sin(a),-math.cos(a),0)); b=out*.1+V((0,0,.9)); P=out*re+V((0,0,h)); r=random.Random(i+3)
        stem([b,b+(P-b)*.55+V((0,0,.12)),P],.015,.010,st)
        leaf(P,out*.75+V((0,0,.62))+V((out.x*.25,0,0)),V((0,0,.6))+V((0,-1,0))*.95-out*.1,sz,m,.5,.027,.70,.18,.6,0,.03,i,r.uniform(-.25,.25))
def light(loc,to,size,power,color):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=srgb(color)[:3]; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return o
def world(c,s):
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; b=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND'); b.inputs[0].default_value=srgb(c); b.inputs[1].default_value=s
def cam(loc,to,lens):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o; return c
def out(path,w,h,samples,transparent=True,q=90):
    S.render.engine='CYCLES'; c=S.cycles; c.samples=samples; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.transparent_max_bounces=24; c.use_adaptive_sampling=True
    S.view_settings.view_transform='AgX'; 
    try: S.view_settings.look='AgX - Medium High Contrast'
    except Exception: pass
    S.view_settings.exposure=.25
    r=S.render; r.film_transparent=transparent; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA' if transparent else 'RGB'; r.filepath=path; r.use_persistent_data=False
    bpy.ops.render.render(write_still=True)
def studio():
    world('#C9D4D6',.35)
    light((-3.6,-3.2,5.2),(0,0,1.9),2.0,520,'#FFE6C4'); light((4.2,1.6,3.6),(0,0,2),1.6,210,'#FFC9A0'); light((2.8,-5,1.6),(0,0,1.8),4,70,'#BFD6E0')
    cam((0,-11,2.6),(0,0,1.93),92)

def cuarto(nivel):
    pared={'poca':'#8FA0A0','media':'#DCCDB6','mucha':'#E3C3A2'}[nivel]
    w=flat('pared',pared,.9,1,3,.04,pared); p=flat('piso','#8A5A3C',.5,1,4,.05,'#74482E')
    mesh('w',[(-9,1.5,-1),(9,1.5,-1),(9,1.5,8),(-9,1.5,8)],[(0,1,2,3)],None,w)
    mesh('m',[(-9,-9,0),(9,-9,0),(9,1.5,0),(-9,1.5,0)],[(0,1,2,3)],None,p)
    # marco de ventana que recorta el sol
    N=flat('marco','#FFFFFF',.8); D=V((.62,.95,-.52)).normalized()
    if nivel!='poca':
        import itertools
        O=V((-.1,1.5,2.35))-D*6; X=V((1,0,0)); Z=V((0,0,1)); 
        def q(x0,x1,z0,z1): mesh('g',[O+X*x0+Z*z0,O+X*x1+Z*z0,O+X*x1+Z*z1,O+X*x0+Z*z1],[(0,1,2,3)],None,N)
        W=1.55;H=1.9; q(-20,-W,-20,20);q(W,20,-20,20);q(-W,W,H,20);q(-W,W,-20,-H);q(-.07,.07,-H,H);q(-W,W,-.07,.07)
        l=bpy.data.lights.new('sol','SUN'); l.energy={'media':1.6,'mucha':8}[nivel]; l.angle={'media':.12,'mucha':.02}[nivel]; l.color=srgb({'media':'#FFE9CC','mucha':'#FFD9A6'}[nivel])[:3]
        o=bpy.data.objects.new('sol',l); o.rotation_euler=D.to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
        for ob in S.objects:
            if ob.name.startswith('g'): ob.visible_camera=False; ob.visible_diffuse=False; ob.visible_glossy=False
    world({'poca':'#8FA6B0','media':'#E9E2D4','mucha':'#F2DFC6'}[nivel],{'poca':.14,'media':.72,'mucha':.72}[nivel])
    if nivel=='poca': light((-4,-2.6,3.4),(0,0,1.7),1.6,95,'#BFD3DC')
    else: light((-3,-6,4),(0,0,1.6),4,170 if nivel=='media' else 110,'#FFF1DD')
def macro():
    world('#16303A',.25)
    leaf(V((-.5,0,.1)),V((.55,0,1)),V((-.1,-1,.1)),3.4,leafmat('m1',None,.42,.45),.5,.2,1.04,.2,.35,0,.03,3,0,60,80)
    leaf(V((1.7,1.2,-.4)),V((-.3,.1,1)),V((.2,-1,.2)),3.2,leafmat('m2',None,.42,.45),.5,.2,1.04,.2,.4,0,.03,5,0,60,80)
    leaf(V((-2.6,1.4,.2)),V((-.2,.1,1)),V((.2,-1,.2)),3.0,leafmat('m1',None,.42,.45),.5,.2,1.04,.2,.4,0,.03,6,0,60,80)
    light((2.6,3.6,3.6),(0,0,1.2),1.2,900,'#FFD3A0'); light((-3.5,-4,3),(0,0,1.3),2,160,'#FFE6C4')
    c=cam((0,-7,1.4),(0,0,1.45),62); c.dof.use_dof=True; c.dof.focus_distance=7; c.dof.aperture_fstop=.6

def grupo(fn,loc=(0,0,0),esc=1,rot=0):
    a=set(S.objects); fn(); M=Matrix.Translation(V(loc))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(esc,4)
    for o in set(S.objects)-a: o.matrix_world=M@o.matrix_world
def vista(ancha):
    c=cam((0,-10,2.35),(0,0,1.86),74)
    if ancha: c.lens=47; c.shift_x=-.20; c.shift_y=.015
    else: c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=41; c.shift_y=-.035
def familia():
    grupo(lambda:monstera(1),(.1,.5,0),1.18)
    grupo(lambda:suegra(1),(-1.75,.35,0),1.0,.5); grupo(lambda:calathea(1),(1.95,.25,0),1.0,.3)
    grupo(lambda:suegra(1),(2.95,-.75,0),.55,1.4); grupo(lambda:monstera(.42),(-2.85,-.55,0),.8,.6); grupo(lambda:calathea(1),(-.85,-1.05,0),.5,2)
    grupo(lambda:monstera(.3),(.95,-1.15,0),.62,-.5)
    cuarto('mucha'); cam((0,-11,2.5),(0,0,1.72),45)
def momento(m):
    pared={'noche':'#5F7A86','tarde':'#D9A277','dia':'#E6DAC6'}[m]
    w=flat('pared',pared,.9,1,3,.04,pared); p=flat('piso','#8A5A3C',.5,1,4,.05,'#74482E')
    mesh('w',[(-9,1.5,-1),(9,1.5,-1),(9,1.5,8),(-9,1.5,8)],[(0,1,2,3)],None,w)
    mesh('m',[(-9,-9,0),(9,-9,0),(9,1.5,0),(-9,1.5,0)],[(0,1,2,3)],None,p)
    N=flat('marco','#FFFFFF',.8); D=V({'noche':(.5,.95,-.45),'tarde':(.95,.95,-.20),'dia':(.30,.95,-.70)}[m]).normalized()
    O=V(({'noche':-.35,'tarde':.25,'dia':-.1}[m],1.5,{'noche':2.6,'tarde':2.2,'dia':2.3}[m]))-D*6
    def q(x0,x1,z0,z1): mesh('g',[O+V((x0,0,z0)),O+V((x1,0,z0)),O+V((x1,0,z1)),O+V((x0,0,z1))],[(0,1,2,3)],None,N)
    W=1.5;H=1.75; q(-20,-W,-20,20);q(W,20,-20,20);q(-W,W,H,20);q(-W,W,-20,-H);q(-.07,.07,-H,H);q(-W,W,-.07,.07)
    l=bpy.data.lights.new('sol','SUN'); l.energy={'noche':2.6,'tarde':7,'dia':7}[m]; l.angle={'noche':.05,'tarde':.05,'dia':.015}[m]; l.color=srgb({'noche':'#A9CBEA','tarde':'#FFAA6A','dia':'#FFF0D6'}[m])[:3]
    o=bpy.data.objects.new('sol',l); o.rotation_euler=D.to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
    for ob in S.objects:
        if ob.name.split('.')[0]=='g': ob.visible_camera=False; ob.visible_diffuse=False; ob.visible_glossy=False
    world({'noche':'#4F7390','tarde':'#EFC3A0','dia':'#F4EEE2'}[m],{'noche':.42,'tarde':.62,'dia':.95}[m])
    light((-3,-6,4),(0,0,1.6),4,{'noche':60,'tarde':80,'dia':150}[m],{'noche':'#9FC0D8','tarde':'#FFD0A8','dia':'#FFF8EC'}[m])
    c=cam((0,-10,2.35),(0,0,1.95),74); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=64; c.shift_y=.01
