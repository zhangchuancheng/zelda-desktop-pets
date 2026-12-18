import bpy as b, math, os, sys, time, bmesh
from math import sin,cos,sqrt,pi,atan2,exp,radians
from mathutils import Vector as V, Matrix
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
args=sys.argv[sys.argv.index('--')+1:]
res,ns=int(args[0]),int(args[1])
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.engine='CYCLES'
scene.render.resolution_x=scene.render.resolution_y=res
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.threads_mode='FIXED'
scene.render.threads=10
scene.cycles.samples=ns
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.max_bounces=4
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=2
scene.cycles.sample_clamp_indirect=2
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=0
world=b.data.worlds.new('Porcelain')
scene.world=world
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.88,.92,1,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.41
def link(data,p=(0,0,0)):
    o=b.data.objects.new(data.name,data);scene.collection.objects.link(o);o.location=p
    return o
cam=link(b.data.cameras.new('Catalog'))
scene.camera=cam;cam.data.type='ORTHO'
tilt=.108
cam.rotation_euler=(-tilt,0,0)
def aim_light(p,size,energy,col):
    l=b.data.lights.new('Softbox','AREA');l.energy=energy;l.color=col;l.shape='DISK';l.size=size
    o=link(l,p);o.rotation_euler=(V((0,1.65,0))-V(p)).to_track_quat('-Z','Y').to_euler()
aim_light((-3.6,5.95,4.4),3.65,362,(1,.87,.72))
aim_light((4.4,3.65,3.1),4.3,147,(.76,.88,1))
aim_light((1.8,4.6,-3.35),2.8,314,(1,.85,.65))
aim_light((-1,1.15,4.1),3,39,(1,.88,.82))
aim_light((-3.4,3.1,-2.45),2.6,127,(.76,.87,1))
materials={}
def rgb(c):
    if not isinstance(c,str):return c
    return tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])
def mat(c):
    if isinstance(c,b.types.Material):return c
    if c in materials:return materials[c]
    m=b.data.materials.new(c);materials[c]=m;m.use_nodes=True
    pr=m.node_tree.nodes.get('Principled BSDF')
    pr.inputs['Base Color'].default_value=(*rgb(c),1)
    pr.inputs['Roughness'].default_value=.37
    pr.inputs['Specular IOR Level'].default_value=.29
    if c in ('130e19','151017','24151c'):
        pr.inputs['Roughness'].default_value=.65;pr.inputs['Specular IOR Level'].default_value=.08
    if c in ('e79b32','f4bc52','ffdc82','c68129','bbc7d2','9eb7c4'):
        pr.inputs['Metallic'].default_value=.43
        pr.inputs['Roughness'].default_value=.33
    return m
def poly(c,pts,fs,bevel=0,smooth=True,name='Sculpt'):
    me=b.data.meshes.new(name);me.from_pydata(pts,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    if smooth:me.shade_smooth()
    me.materials.append(mat(c));o=link(me)
    if bevel:
        mod=o.modifiers.new('Fillet','BEVEL');mod.width=bevel;mod.segments=4;mod.limit_method='ANGLE'
        n=o.modifiers.new('Weighted','WEIGHTED_NORMAL');n.keep_sharp=True
    return o
def make_floor():
    m=b.data.materials.new('Ground');m.use_nodes=True
    a=m.node_tree;n=a.nodes
    ao=n.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=.72;ao.samples=5
    e=n.new('ShaderNodeEmission');e.inputs['Strength'].default_value=1.015
    ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp
    r.elements[0].color=(.25,.20,.17,1);r.elements[1].color=(1,1,1,1)
    r.elements.new(.77).color=(.72,.70,.68,1)
    a.links.new(ao.outputs['AO'],ramp.inputs[0]);a.links.new(ramp.outputs[0],e.inputs['Color'])
    a.links.new(e.outputs[0],n.get('Material Output').inputs[0])
    o=poly(m,[(-80,0,80),(80,0,80),(80,0,-80),(-80,0,-80)],[(0,1,2,3)])
    o.visible_diffuse=False;o.visible_glossy=False
make_floor()
fixed=set(scene.objects)
gold='f4bc52';g2='e79b32';g3='ffdc82';silver='bbc7d2';ivory='fff4dd';white='fcf6ec';ink='151017';navy='19335b';soft='ffcc9f';light='ffd6ae';brown='733928';dark='372332';pink='e8454e';aqua='009fa6';teal='067575';jade='15835f'
# Smooth custom profile surfaces. Coordinates are horizontal, vertical, toward camera.
def grid(c,verts,rows,n,cap=True,bevel=0,**kw):
    f=[(a*n+j,a*n+(j+1)%n,(a+1)*n+(j+1)%n,(a+1)*n+j) for a in range(rows-1) for j in range(n)]
    if cap:f.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(rows-1),n*rows))])
    return poly(c,verts,f,bevel,**kw)
def interp(data,steps=6):
    if len(data)<2:return data
    ar=[data[0]]+list(data)+[data[-1]];out=[]
    for i in range(1,len(ar)-2):
        a,b,c,d=ar[i-1:i+3]
        for n in range(steps):
            u=n/steps
            out.append(tuple(y+.5*u*(z-x+u*(2*x-5*y+4*z-w+u*(3*y-3*z+w-x))) for x,y,z,w in zip(a,b,c,d)))
    return out+[data[-1]]
ballm={}
def ball(c,p,r,rz=0,ry=0,rx=0):
    if isinstance(r,(float,int)):r=(r,r,r)
    n=48 if max(r)>.26 else 28
    k=(c,n)
    if k not in ballm:
        pr=[(sin(t),cos(t)) for t in [-pi/2+.0001+(pi-.0002)*j/(n//2) for j in range(n//2+1)]]
        pts=[(ra*sin(i*2*pi/n),h,ra*cos(i*2*pi/n)) for h,ra in pr for i in range(n)]
        o=grid(c,pts,len(pr),n);ballm[k]=o.data
    else:o=link(ballm[k])
    o.location=p;o.scale=r;o.rotation_euler=(rx,ry,rz)
    return o
def lathe(c,prof,be=.014,cx=0,cz=0,n=72):
    pts=[]
    for row in prof:
        y,r=row[:2];s=row[2] if len(row)>2 else r
        for i in range(n):
            t=2*pi*i/n;pts.append((cx+sin(t)*r,y,cz+cos(t)*s))
    return grid(c,pts,len(prof),n,bevel=be)
def band(c,y,rx,rz,h,tilt=0,z=0,x=0):
    o=lathe(c,[(-h/2,rx,rz),(h/2,rx,rz)],min(.014,h*.29));o.location=(x,y,z);o.rotation_euler[2]=tilt
    return o
def sweep(c,ps,depth=1.0,res=7,ref=(0,0,1),n=20):
    dat=interp(ps,res);pts=[];last=None
    for j,row in enumerate(dat):
        a=V(row[:3]);r=max(.001,row[3]);q=max(.001,row[4]) if len(row)>4 else depth*r
        t=(V(dat[min(j+1,len(dat)-1)][:3])-V(dat[max(j-1,0)][:3])).normalized()
        u=t.cross(V(ref))
        if u.length<.005:u=last or t.cross(V((0,1,0)))
        u.normalize()
        if last and last.dot(u)<0:u=-u
        v=t.cross(u).normalized();last=u
        for i in range(n):
            f=2*pi*i/n;pts.append(a+u*(r*cos(f))+v*(q*sin(f)))
    return grid(c,pts,len(dat),n)
def tube(c,ps,r,**kw):return sweep(c,[(*p,r) for p in ps],**kw)
def bead(c,p,r):
    return ball(c,p,(r,r,r*.74))
def patch(c,xy,z,d=.045,bv=.012):
    n=len(xy);pts=[(x,y,z+e) for e in [-d/2,d/2] for x,y in xy]
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return poly(c,pts,fs,bv)
def gem(c,x,y,z,w,h,rim=gold):
    for a,k,d in [(rim,1,0),(c,.72,.023)]:
        if a:patch(a,[(x,y+h*k),(x+w*k,y),(x,y-h*k),(x-w*k,y)],z+d,.048,.012)
def hoop(c,x,y,z,rx,ry,rr=.018,turn=0):
    ps=[(x+rx*cos(t)*cos(turn),y+ry*sin(t),z-rx*cos(t)*sin(turn)) for t in [2*pi*i/40 for i in range(41)]]
    return tube(c,ps,rr,res=2,n=12)
def flower(x,y,z,c='ed2737',r=.205):
    for i in range(5):
        t=i*2*pi/5+.15
        ball(c,(x-r*.51*sin(t),y+r*.51*cos(t),z+.011*i),(r*.39,r*.56,r*.24),t)
    bead('ffb637',(x,y,z+r*.29),r*.25)
def swap(ps,sg):
    return [(x*sg,*v) for x,*v in ps]
def hairlock(c,sg,pts,depth=.74):return sweep(c,swap(pts,sg),depth,n=28)
def eyez(x,y):
    return .746*sqrt(max(.001,1-(x/.797)**2-((y-2.235)/.813)**2))
def cheeks(c):
    m=mat(c).copy();t=m.node_tree;v=t.nodes.new('ShaderNodeVertexColor');v.layer_name='Pigment'
    t.links.new(v.outputs[0],t.nodes.get('Principled BSDF').inputs['Base Color'])
    return m
def face(c=soft,hair='aa4e1c',ears=1,lash=True,one=0,eyes=ink,smirk=False,brows=None):
    n=144;pts=[];colors=[];co=rgb(c)
    for j in range(97):
        t=-pi/2+.001+(pi-.002)*j/96
        h=2.235+.813*sin(t)
        for i in range(n):
            a=2*pi*i/n;x=.797*sin(a)*cos(t);z=.746*cos(a)*cos(t)
            u=exp(-((abs(x)-.445)**2/.024+(h-2.012)**2/.011)) if z>.23 else 0
            if z>.25:z+=.058*exp(-((x/.067)**2+((h-2.067)/.059)**2))
            pts.append((x,h,z));colors.extend([co[0]*(1+.065*u),co[1]*(1-.35*u),co[2]*(1-.22*u),1])
    o=grid(cheeks(c),pts,97,n)
    att=o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    att.data.foreach_set('color',colors)
    for s in [-1,1]:
        if ears:
            if ears==1:ball(c,(s*.775,2.14,-.01),(.132,.188,.122))
            else:
                e=1.11 if ears==2 else 1.235
                hairlock(c,s,[(.635,2.055,-.034,.077),(.785,2.105,-.03,.15),(.969,2.213,-.015,.082),(e,2.347,-.018,.007)],.69)
                hairlock('da8561' if c in [soft,light] else '8e4a34',s,[(.76,2.10,.066,.014),(.841,2.144,.067,.065),(e-.092,2.266,.009,.002)],.27)
        if one and s!=one:continue
        x=.304*s;y=2.228;z=eyez(x,y)
        if one:ball('fc8d22',(x,y,z+.004),(.110,.193,.036),s*.07,s*.365)
        ball(eyes,(x,y,z+(.027 if one else -.002)),(.077,.175,.034),s*.07,s*.37)
        if lash:
            hairlock(eyes,s,[(.287,2.367,.681,.021),(.358,2.34,.666,.022),(.410,2.393,.622,.005)],.73)
        if brows!=False:
            ps=[(.197,2.548,.006),(.261,2.581,.026),(.349,2.577,.022),(.406,2.543,.003)]
            sweep(brows or hair,[(s*x,y,eyez(x,y)+.008,r) for x,y,r in ps],.7)
    ps=[(-.135,1.935),(-.085,1.913),(0,1.908),(.080,1.92),(.145,1.97 if smirk else 1.946)]
    tube(('50201e' if c in ('98512f','bb6a37','bf8059') else '913a28') if not one else '163543',[(x,y,eyez(x,y)+.009) for x,y in ps],.013)
    for x,y in [ps[0],ps[-1]]:bead(('50201e' if c in ('98512f','bb6a37','bf8059') else '913a28') if not one else '163543',(x,y,eyez(x,y)+.008),.013)
def cap(c,front=.735,fall=.92,rx=.874,ry=.894,rz=.831):
    pts=[];n=92;nr=31
    for j in range(nr):
        for i in range(n):
            t=i*2*pi/n
            end=front+fall*(1-cos(t))*.79+.18*sin(t)**2
            a=.001+(end-.001)*min(j,28)/28
            a+=.012*max(0,j-28)
            k=[1,.979,.85][max(0,j-28)]
            pts.append((rx*k*sin(t)*sin(a),2.23+ry*k*cos(a),rz*k*cos(t)*sin(a)))
    return grid(c,pts,nr,n)
def parted(c,flip=1,bob=False,long=False):
    cap(c,.78,.97)
    if long:
        ball(c,(0,1.913,-.467),(.935,1.133,.463))
        for s in [-1,1]:
            hairlock(c,s,[(.49,2.56,-.33,.155),(.68,2.02,-.27,.234),(.722,1.37,-.31,.225),(.601,.974,-.29,.064),(.635,.95,-.25,.001)])
    if bob:ball(c,(0,2.18,-.278),(.946,.902,.62))
    for s in [-1,1]:
        f=.12*flip*s
        hairlock(c,s,[(f-.055,2.936,.31,.042),(f+.09,2.922,.438,.129),(.478+f*.36,2.782,.543,.153),(.655,2.55,.479,.106),(.694,2.351,.398,.009)],.87)
        if bob:
            hairlock(c,s,[(.667,2.625,.169,.107),(.808,2.315,.143,.132),(.83,1.993,.09,.13),(.877,1.826,.044,.047),(.94,1.82,.025,.003)])
def braid(c,ps,r=.066):
    steps=interp(ps,4)
    for i,(x,y,z) in enumerate(steps):ball(c,(x,y,z),(r*.88,r*1.16,r*.75),(.54 if i%2 else -.54))
def chain(c,width,y1,y2,z,r=.018):
    tube(c,[(s*width,y1+.04,-.018) for s in [-1]]+[(-width*.84,y1,.211),(0,y2,z),(width*.84,y1,.211),(width,y1+.04,-.018)],r)
def shirt(c,low=.838):
    lathe(c,[(low,.33,.25),(.975,.301,.248),(1.185,.341,.27),(1.34,.315,.234),(1.402,.183,.17)],.04)
def skirt(c,lo=.385,r=.455,top=.921,a=.312,s=.754):
    lathe(c,[(lo,r,r*s),(lo+.064,r*.994,r*.989*s),(top-.08,a+.031,(a+.031)*s),(top,a,a*s)],.03)
def legs(stock='ffd6ae',boot='803d27',trim=None,h=.39,sandal=False):
    for s in [-1,1]:
        x=s*.179
        ball(stock,(x,.508,.008),(.132,.392,.134))
        ball(boot,(x,.092 if sandal else .069,.06),(.161,.086,.222) if sandal else (.164,.064,.209),0,.12*s)
        ball(stock if sandal else boot,(x,.166 if sandal else .142,.062),(.157,.115,.214) if sandal else (.161,.130,.213),0,.12*s)
        if sandal:
            ball(boot,(x,.183,.125),(.165,.112,.067),0,.12*s)
        else:
            lathe(boot,[(.112,.142,.146),(h-.026,.159,.149),(h,.15,.145)],.021,x)
            if trim:band(trim,h-.018,.166,.157,.053,x=x)
def arms(skin,cloth=None,mode=1,glove=None,cuff=None):
    for s in [-1,1]:
        arm=[(.235,1.271,.003,.116),(.351,1.206,.024,.111),(.47,1.045,.052,.092),(.578,.928,.118,.08)]
        hairlock(skin,s,arm,1)
        if mode==1 and cloth:
            hairlock(cloth,s,[(.218,1.278,0,.119),(.301,1.24,0,.149),(.409,1.137,.031,.142)],.97)
        if mode==2 and cloth:
            hairlock(cloth,s,[(.23,1.267,0,.13),(.335,1.199,.024,.147),(.487,1.022,.054,.104),(.549,.963,.087,.106)],1)
        if mode==3 and cloth:
            hairlock(cloth,s,[(.197,1.29,0,.128),(.36,1.195,0,.192),(.485,1.063,.042,.172),(.54,.981,.082,.098)],.96)
        if cuff:hairlock(cuff,s,[(.486,1.031,.064,.113),(.528,.985,.086,.108),(.562,.956,.095,.102)],1)
        cl=glove or skin
        ball(cl,(s*.605,.881,.145),(.085,.14,.088),.79*s,-.12*s)
        ball(cl,(s*.561,.9,.217),(.046,.072,.046),s*.19)
def pose(yaw,roll=0):
    f=V((0,2.23,0))
    M=Matrix.Translation(f) @ Matrix.Rotation(radians(yaw),4,'Y') @ Matrix.Rotation(radians(roll),4,'Z') @ Matrix.Translation(-f)
    b.context.view_layer.update()
    for o in scene.objects:
        if o not in fixed:o.matrix_world=M@o.matrix_world
def neck(c):
    angles=[(-5,-2),(5,-3),(-6,-6),(4,-2),(-5,1),(-5,2),(5,4),(-4,6),(2,-3),(-3,2),(4,1),(-3,-2)]
    pose(*angles[char_id-1])
    ball(c,(0,1.439,0),(.162,.19,.133))
def ribbon(c,x,y,z,r=.1):
    for s in [-1,1]:
        ball(c,(x+s*.92*r,y,z),(r,r*.73,r*.53),s*.193)
        sweep(c,[(x+s*.36*r,y,z-.02,r*.31),(x+s*r,y-r*.96,z-.03,r*.36),(x+s*r*1.44,y-1.9*r,z-.033,r*.402)],.45)
    bead(c,(x,y,z+.044),.54*r)

