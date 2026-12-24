import bpy,math; exec(open('/home/claude/pp/people.py').read()); import json
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.40,.62,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
s=bpy.data.objects.new('S',bpy.data.lights.new('S','SUN')); sc.collection.objects.link(s); s.rotation_euler=(.85,.45,.2); s.data.energy=3.6; s.data.color=(1,.92,.8); s.data.angle=.03
c=bpy.data.objects.new('C',bpy.data.cameras.new('C')); sc.collection.objects.link(c); sc.camera=c; c.location=(0,-2.5,1.5); c.rotation_euler=(math.radians(89),0,0); c.data.lens=85; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x=330; sc.render.resolution_y=440; sc.render.image_settings.file_format='PNG'
F={'F08':'Female_Adult_08','M12':'Male_Adult_12','F03':'Female_Adult_03','M18':'Male_Adult_18','F17':'Female_Adult_17','M04':'Male_Adult_04'}
for k,n in F.items():
    p=Person(n); p.pose('idle_neutral_01',12,(0,0,0),face=-84); bpy.context.view_layer.update(); hd=max((p.arm.matrix_world@b.head).z for b in p.arm.pose.bones); c.location.z=hd-.20; c.data.sensor_width=36; sc.render.filepath=f'/tmp/pt_{k}.png'; bpy.ops.render.render(write_still=True)
    for o in p.mesh+[p.arm]: bpy.data.objects.remove(o,do_unlink=True)
