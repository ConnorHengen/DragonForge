"""Run with bpy in a disposable extension repository.

Set BLENDER_USER_RESOURCES to an empty temporary directory and pass a v9
extension ZIP as the final argument. Never operate on a real user profile.
"""
from pathlib import Path
import os
import sys
import bpy

root = Path(os.environ['BLENDER_USER_RESOURCES']).resolve()
repo = next(r for r in bpy.context.preferences.extensions.repos if r.module == 'user_default')
target = Path(repo.directory).resolve()
if not target.is_relative_to(root) or (target / 'dragonforge').exists():
    raise RuntimeError('Use an empty temporary Blender profile')
current = Path(__file__).resolve().parents[1] / 'DragonForge.zip'

def install(archive):
    result = bpy.ops.extensions.package_install_files(
        filepath=str(archive), repo='user_default', enable_on_install=True)
    assert result == {'FINISHED'}
    assert 'bl_ext.user_default.dragonforge' in bpy.context.preferences.addons

install(Path(sys.argv[-1]).resolve())
install(current)
import bl_ext.user_default.dragonforge as d
assert d._user_repository(bpy.context) == repo
assert d.art.trim == d.mapping.trim
assert bpy.ops.extensions.package_uninstall(
    repo_directory=repo.directory, repo_index=-1, pkg_id='dragonforge') == {'FINISHED'}
assert 'bl_ext.user_default.dragonforge' not in bpy.context.preferences.addons
assert not (target / 'dragonforge' / 'blender_manifest.toml').exists()
install(current)
