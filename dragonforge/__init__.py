import bpy
from bpy.props import IntProperty,FloatProperty,EnumProperty,PointerProperty
from types import SimpleNamespace
from mathutils import Vector
from importlib import import_module, invalidate_caches, reload
import sys

# A replaced ZIP can leave old child modules loaded. Refresh dependencies
# before importing any new consumer, including during recovery from a failed load.
def _load_modules():
    invalidate_caches()
    for name in ('art','mapping','contours','worlds','model','provinces','build'):
        qualified = f'{__package__}.{name}'
        cached = sys.modules.get(qualified)
        globals()[name] = reload(cached) if cached is not None else import_module(qualified)


_load_modules()
from .build import Builder,names,stages


def previous_output(ob):
    if ob.type!='MESH' or not ob.name.startswith('DragonForge • '):return False
    m=ob.data
    return bool(m.color_attributes.get('Light') and len(m.materials)==1 and
                m.materials[0] and m.materials[0].name.startswith('DragonForge • '))


def show_atlas(space,scale):
    space.shading.type='MATERIAL'
    space.clip_end=max(space.clip_end,600*scale)
    space.clip_start=min(space.clip_start,.1*scale)
    view=space.region_3d
    view.view_perspective='PERSP'
    view.view_rotation=Vector((-34,79,-54)).to_track_quat('-Z','Y')
    view.view_location=(0,0,8*scale)
    view.view_distance=133*scale


# Blender saves enum numbers in .blend files. Keep the 0.17 assignments
# stable even when the dropdown is reordered or new presets are added.
PRESET_IDS={'Haunted Hippo Hotel':0,'Mummy Mau Mall':1,'Tomb Toad Tomb':2,
            'Cursed Cobra Crypt':103,'Voodoo Vulture Valley':104,
            'JarHead Jungle':105,'Necro Nilecrocodile Nautical Marina':106,
            'Skeletal Scarab Silos Farm':107}

def repair_preset(settings):
    if settings.preset not in names:
        settings.preset='Haunted Hippo Hotel'
        return True
    return False

@bpy.app.handlers.persistent
def repair_loaded_presets(_):
    for scene in bpy.data.scenes:
        if scene.is_editable and scene.is_property_set('dragonforge'):
            repair_preset(scene.dragonforge)

class DFSettings(bpy.types.PropertyGroup):
    hide_previous:bpy.props.BoolProperty(name='Hide previous levels in viewport',default=True,
        description='Keep earlier DragonForge output in the file and hide it in this view layer')
    preset:EnumProperty(name='Level preset',items=[(n,n,'',PRESET_IDS[n]) for n in names],default='Haunted Hippo Hotel')
    seed:IntProperty(name='Seed',default=17,min=0)
    scale:FloatProperty(name='Level scale',default=1,min=.05,max=20)
    jump_height:FloatProperty(name='Jump height',default=1.1,min=.5,max=3)
    jump:FloatProperty(name="Jump range",default=3.5,min=2,max=6,description="Assumed horizontal jump in unscaled level units")
    resolution:EnumProperty(name='Atlas',items=[(str(i),f'{i} × {2*i}','') for i in (288,576,864,1152)],default='864')
    bright:FloatProperty(name='Vertex illumination',default=1.15,min=.2,max=2)
    finish_view:EnumProperty(name='Final view',items=[
        ('OVERVIEW','Overview','See the whole level'),
        ('START','Arrival','View the level from its approach'),
        ('RETURN','Overlook','Look back toward the approach'),
        ('AUTO','Automatic','Start inside the mall and above outdoor levels')],
        default='AUTO')
    mode:EnumProperty(name='Output',items=[('ONE','Continuous level',''),('GRID','Spatial chunks',''),('SOURCE','By atlas tile','')])

active=None
class DFGenerate(bpy.types.Operator):
    bl_idname='dragonforge.generate'
    bl_label='Generate Complete Textured Level'
    bl_options={'REGISTER','UNDO'}
    @classmethod
    def poll(cls,c):return active is None and c.mode=='OBJECT'
    def execute(self,c):
        global active
        s=c.scene.dragonforge
        if repair_preset(s):
            self.report({'WARNING'},'Saved preset unavailable. Using Haunted Hippo Hotel.')
        cfg=SimpleNamespace(**{k:getattr(s,k) for k in DFSettings.__annotations__})
        cfg.index=names.index(cfg.preset)
        cfg.res=int(cfg.resolution)
        self.build=Builder(cfg)
        self.steps=self.build.run()
        self.paused=self.stop=False
        self.status='Starting'
        self.old=[ob for ob in c.view_layer.objects if cfg.hide_previous and previous_output(ob)]
        self.area=c.area if c.area and c.area.type=='VIEW_3D' else None
        self.title=cfg.preset
        self.progress=0
        if self.area:
            show_atlas(c.space_data,cfg.scale)
        self.scene=c.scene
        self.timer=c.window_manager.event_timer_add(.18,window=c.window)
        c.window_manager.modal_handler_add(self)
        active=self
        return {'RUNNING_MODAL'}
    def cancel(self,c):
        global active
        c.window_manager.event_timer_remove(self.timer)
        self.build.discard()
        active=None
    def modal(self,c,e):
        if e.type=='ESC' or self.stop or c.scene!=self.scene:
            self.cancel(c)
            return {'CANCELLED'}
        if e.type!='TIMER' or self.paused:return {'PASS_THROUGH'}
        for area in c.screen.areas:
            if area.type=='VIEW_3D':area.tag_redraw()
        try:
            stage=next(self.steps)
            self.progress+=1
            self.status=f'{self.progress}/{len(stages)}  {stage}'
        except StopIteration:
            self.cancel(c)
            for ob in self.old:
                if ob and ob.name in c.view_layer.objects:ob.hide_set(True)
            for ob in c.selected_objects:ob.select_set(False)
            for ob in self.build.results:
                ob.select_set(True)
            c.view_layer.objects.active=self.build.results[0]
            choice=self.build.c.finish_view
            if choice=='AUTO':
                choice='START' if self.build.c.index in (1,3) else 'OVERVIEW'
            if choice!='OVERVIEW' and self.area and self.area.type=='VIEW_3D':
                view=self.area.spaces.active.region_3d
                eye,goal=[Vector(self.build.position(p)) for p in self.build.overlook]
                if choice=='RETURN':eye,goal=goal,eye
                view.view_perspective='PERSP'
                view.view_rotation=(goal-eye).to_track_quat('-Z','Y')
                view.view_location=goal
                view.view_distance=(goal-eye).length
            count=sum(len(ob.data.polygons) for ob in self.build.results)
            self.report({'INFO'},f'DragonForge 0.21.0 • {count:,} triangles • packed atlas')
            return {'FINISHED'}
        except Exception as err:
            self.cancel(c)
            self.report({'ERROR'},str(err))
            return {'CANCELLED'}
        return {'RUNNING_MODAL'}

class DFControl(bpy.types.Operator):
    bl_idname='dragonforge.control'
    bl_label='Control construction'
    stop:bpy.props.BoolProperty()
    def execute(self,c):
        if active:
            active.stop=self.stop
            active.paused=not active.paused
        return {'FINISHED'}

def _user_repository(context):
    # Only expose removal for this exact extension in a writable user repo.
    for repo in context.preferences.extensions.repos:
        if (__package__ == f'bl_ext.{repo.module}.dragonforge' and repo.enabled
                and repo.source == 'USER' and repo.directory):
            return repo
    return None


class DRAGONFORGE_MT_uninstall(bpy.types.Menu):
    bl_label = 'Uninstall DragonForge?'

    def draw(self, context):
        repo = _user_repository(context)
        if repo is None or active:
            return
        self.layout.label(text='Remove the extension from Blender?', icon='QUESTION')
        self.layout.label(text='Your generated meshes will stay in the scene.')
        # Blender owns the operator lifecycle, including unloading this menu.
        op = self.layout.operator('extensions.package_uninstall',
                                  text='Confirm Uninstall', icon='TRASH')
        op.repo_directory = repo.directory
        op.repo_index = -1
        op.pkg_id = 'dragonforge'


class DFPanel(bpy.types.Panel):
    bl_label='DragonForge 0.21.0'
    bl_idname='DF_PT_builder'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='DragonForge'
    def draw(self,c):
        l=self.layout
        if active:
            l.label(text=active.title)
            l.label(text=active.status)
            l.operator('dragonforge.control',text='Resume' if active.paused else 'Pause').stop=False
            l.operator('dragonforge.control',text='Cancel').stop=True
        else:
            settings=c.scene.dragonforge
            for k in DFSettings.__annotations__:
                l.prop(settings,k)
            l.operator('dragonforge.generate',text='GENERATE COMPLETE TEXTURED LEVEL')

            if _user_repository(c):
                l.separator()
                l.menu('DRAGONFORGE_MT_uninstall', text='Uninstall DragonForge…', icon='TRASH')

classes=(DFSettings,DFGenerate,DFControl,DRAGONFORGE_MT_uninstall,DFPanel)
def register():
    for cls in classes:bpy.utils.register_class(cls)
    bpy.types.Scene.dragonforge=PointerProperty(type=DFSettings)
    bpy.app.handlers.load_post.append(repair_loaded_presets)
def unregister():
    bpy.app.handlers.load_post.remove(repair_loaded_presets)
    del bpy.types.Scene.dragonforge
    for cls in reversed(classes):bpy.utils.unregister_class(cls)
