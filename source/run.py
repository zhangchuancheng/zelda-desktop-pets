import os,bpy as b
here=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(here,'sculpt.py'),encoding='utf-8-sig').read(),'sculpt.py','exec'))
exec(compile(open(os.path.join(here,'models.py'),encoding='utf-8-sig').read(),'models.py','exec'))
for arg in args[2:]:
    i=int(arg);char_id=i
    make(i)
    b.context.view_layer.update()
    pts=[]
    for obj in scene.objects:
        if obj not in fixed:
            matw=obj.matrix_world
            pts.extend(matw@V(p) for p in obj.bound_box)
    a=max(p.y for p in pts)
    t={1:3.654,2:3.21,3:3.83,4:3.2,5:3.69,6:3.19,7:3.19,8:3.18,9:3.2,10:4.09,11:3.55,12:3.49}[i]
    print("HEIGHT EST",a,flush=True)
    cam.data.ortho_scale=t*1.205
    cam.location=(0,t*.495+14*sin(tilt),14*cos(tilt))
    scene.render.filepath=os.path.join(base,f'view-{res}-{i:02d}.png')
    b.ops.render.render(write_still=True)
    for obj in list(scene.objects):
        if obj not in fixed:b.data.objects.remove(obj,do_unlink=True)
