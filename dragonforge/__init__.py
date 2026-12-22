import bpy
from bpy.props import IntProperty,FloatProperty,EnumProperty,PointerProperty
from types import SimpleNamespace
from .build import Builder,names,stages

class DFSettings(bpy.types.PropertyGroup):
    preset:EnumProperty(name='Level preset',items=[(n,n,'') for n in names])
    seed:IntProperty(name='Seed',default=17,min=0)
    scale:FloatProperty(name='Level scale',default=1,min=.05,max=20)
    geometry:IntProperty(name='Geometry',default=2,min=1,max=4)
    arch:IntProperty(name='Roof ornament',default=2,min=1,max=4)
    interior:IntProperty(name='Interior patterns',default=2,min=1,max=3)
    terrain:IntProperty(name='Terrain',default=2,min=1,max=4)
    decor:IntProperty(name='Vegetation and props',default=2,min=1,max=4)
    resolution:EnumProperty(name='Atlas',items=[(str(i),f'{i} × {2*i}','') for i in (288,576,1152)],default='576')
    bright:FloatProperty(name='Vertex illumination',default=1.15,min=.2,max=2)
    mode:EnumProperty(name='Output',items=[('ONE','Continuous level',''),('GRID','Spatial chunks',''),('SOURCE','Editable by stage','')])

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
        cfg=SimpleNamespace(**{k:getattr(s,k) for k in DFSettings.__annotations__})
        cfg.index=names.index(cfg.preset)
        cfg.res=int(cfg.resolution)
        self.build=Builder(cfg)
        self.steps=self.build.run()
        self.paused=self.stop=False
        self.status='Starting'
        if c.area and c.area.type=='VIEW_3D':
            view=c.space_data.region_3d
            view.view_location=(0,0,4*cfg.scale)
            view.view_distance=90*cfg.scale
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
            self.status=f'{stages.index(stage)+1}/16  {stage}'
        except StopIteration:
            self.cancel(c)
            self.report({'INFO'},'DragonForge level generated')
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

class DFPanel(bpy.types.Panel):
    bl_label='DragonForge'
    bl_idname='DF_PT_builder'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='DragonForge'
    def draw(self,c):
        l=self.layout
        if active:
            l.label(text=active.status)
            l.operator('dragonforge.control',text='Resume' if active.paused else 'Pause').stop=False
            l.operator('dragonforge.control',text='Cancel').stop=True
        else:
            for k in DFSettings.__annotations__:l.prop(c.scene.dragonforge,k)
            l.operator('dragonforge.generate',text='GENERATE COMPLETE TEXTURED LEVEL')

classes=(DFSettings,DFGenerate,DFControl,DFPanel)
def register():
    for cls in classes:bpy.utils.register_class(cls)
    bpy.types.Scene.dragonforge=PointerProperty(type=DFSettings)
def unregister():
    del bpy.types.Scene.dragonforge
    for cls in reversed(classes):bpy.utils.unregister_class(cls)
