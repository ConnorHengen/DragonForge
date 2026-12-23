"""Run with bpy 5.1 in a disposable profile, passing the V16 archive."""
from pathlib import Path
import os, sys, tempfile
import bpy

root=Path(os.environ['BLENDER_USER_RESOURCES']).resolve()
repo=next(r for r in bpy.context.preferences.extensions.repos if r.module=='user_default')
assert Path(repo.directory).resolve().is_relative_to(root)
assert not (Path(repo.directory)/'dragonforge').exists()

def install(path):
    assert bpy.ops.extensions.package_install_files(filepath=str(path.resolve()),
        repo='user_default',enable_on_install=True)=={'FINISHED'}

install(Path(sys.argv[-1]))
with tempfile.TemporaryDirectory() as tmp:
    scene=bpy.context.scene
    scene.dragonforge.preset='Hotel Gardens'
    scene.dragonforge.seed=42
    bpy.data.scenes.new('Retired').dragonforge.preset='Marina'
    path=str(Path(tmp)/'legacy.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)
    install(Path(__file__).resolve().parents[1]/'DragonForge.zip')
    import bl_ext.user_default.dragonforge as d
    assert bpy.ops.dragonforge.generate()=={"RUNNING_MODAL"}
    assert d.active.build.c.preset=="Haunted Hippo Hotel"
    assert d.active.build.c.index==0
    list(d.active.steps)
    assert d.active.build.results[0].data.polygons
    d.active.cancel(bpy.context)
    bpy.ops.wm.open_mainfile(filepath=path)
    assert all(s.dragonforge.preset=='Haunted Hippo Hotel' for s in bpy.data.scenes)
    settings=bpy.context.scene.dragonforge
    assert settings.seed==42
    for name in d.names:
        settings.preset=name
        assert not d.repair_preset(settings) and settings.preset==name
    print('Preset migration passed')
