"""Thin GPU layer: device, buffers, bottom/top level acceleration structures."""
import os, numpy as np, slangpy as spy
HERE=os.path.dirname(os.path.abspath(__file__))
BU=spy.BufferUsage
class Gpu:
    def __init__(s, api=None, defines=None):
        api=api or os.environ.get('CITY_API','d3d12')
        s.dev=spy.Device(type=getattr(spy.DeviceType,api), enable_debug_layers=False, shader_cache_path=os.path.join(HERE,'..','cache','shaders'),
            compiler_options={'include_paths':[os.path.join(HERE,'shaders')],'defines':defines or {},
                              'optimization':spy.SlangOptimizationLevel.maximal,'floating_point_mode':spy.SlangFloatingPointMode.fast})
        s.api=api
    def buf(s, arr, label='', extra=BU.none):
        arr=np.ascontiguousarray(arr); st=arr.dtype.itemsize if arr.ndim==1 else arr.dtype.itemsize*int(np.prod(arr.shape[1:]))
        if arr.dtype.names: arr=np.frombuffer(arr.tobytes(),np.uint8).copy()
        return s.dev.create_buffer(size=arr.nbytes, struct_size=st, usage=BU.shader_resource|BU.unordered_access|BU.copy_destination|BU.copy_source|extra, data=arr, label=label)
    def empty(s, n, stride, label='', extra=BU.none):
        return s.dev.create_buffer(size=n*stride, struct_size=stride, usage=BU.shader_resource|BU.unordered_access|BU.copy_destination|BU.copy_source|extra, label=label)
    def kernel(s, module, entry):
        return s.dev.create_compute_kernel(s.dev.load_program(module,[entry]))
    def tex(s, arr, fmt=None, mips=False, label=''):
        arr=np.ascontiguousarray(arr); h,w=arr.shape[:2]
        fmt=fmt or {('float32',4):spy.Format.rgba32_float,('float16',4):spy.Format.rgba16_float,('uint8',4):spy.Format.rgba8_unorm,('float32',1):spy.Format.r32_float}[(arr.dtype.name,arr.shape[2] if arr.ndim==3 else 1)]
        U=spy.TextureUsage
        t=s.dev.create_texture(format=fmt,width=w,height=h,mip_count=spy.ALL_MIPS if mips else 1,usage=U.shader_resource|U.unordered_access|U.render_target if mips else U.shader_resource|U.unordered_access,label=label)
        t.copy_from_numpy(arr)
        if mips:
            e=s.dev.create_command_encoder(); e.generate_mips(t); s.dev.submit_command_buffer(e.finish())
        return t
class Accel:
    """verts (N,3) f32, tris (M,3) u32 relative to vertex offset; meshes list of (v0,nv,t0,nt)"""
    def __init__(s,g,verts,tris,meshes):
        s.g=g; d=g.dev; E=BU.acceleration_structure_build_input
        s.vb=g.buf(verts.astype(np.float32),'verts',E); s.ib=g.buf(tris.astype(np.uint32),'tris',E)
        s.blas=[]; scratch=None; ssz=0
        descs=[]
        for v0,nv,t0,nt in meshes:
            inp=spy.AccelerationStructureBuildInputTriangles({'vertex_buffers':[spy.BufferOffsetPair(s.vb,int(v0)*12)],'vertex_format':spy.Format.rgb32_float,'vertex_count':int(nv),'vertex_stride':12,
                'index_buffer':spy.BufferOffsetPair(s.ib,int(t0)*12),'index_format':spy.IndexFormat.uint32,'index_count':int(nt)*3,'flags':spy.AccelerationStructureGeometryFlags.opaque})
            bd=spy.AccelerationStructureBuildDesc({'inputs':[inp],'flags':spy.AccelerationStructureBuildFlags.prefer_fast_trace})
            sz=d.get_acceleration_structure_sizes(bd); descs.append((bd,sz)); ssz=max(ssz,sz.scratch_size)
        scratch=d.create_buffer(size=int(ssz)+65536,usage=BU.unordered_access,label='scratch')
        for i in range(0,len(descs),16):
            for bd,sz in descs[i:i+16]:
                b=d.create_acceleration_structure(kind=spy.AccelerationStructureKind.bottom_level,size=sz.acceleration_structure_size)
                e=d.create_command_encoder(); e.build_acceleration_structure(bd,b,None,spy.BufferOffsetPair(scratch,0)); d.submit_command_buffer(e.finish()); s.blas.append(b)
        d.wait(); s.handles=np.array([np.frombuffer(s._h(b),np.uint64)[0] for b in s.blas],np.uint64)
        s.tlas=None; s.n=0
    def _h(s,b):
        i=spy.AccelerationStructureInstanceDesc(); i.acceleration_structure=b.handle; return i.to_numpy()[56:64].tobytes()
    DT=np.dtype([('m','<f4',(12,)),('idmask','<u4'),('off','<u4'),('h','<u8')])
    def build_tlas(s,xf,mesh_ids,masks=None):
        """xf (N,3,4) row major"""
        n=len(xf); a=np.zeros(n,s.DT); a['m']=xf.reshape(n,12); m=np.full(n,255,np.uint32) if masks is None else masks.astype(np.uint32)
        a['idmask']=np.arange(n,dtype=np.uint32)|(m<<24); a['off']=(2<<24) if s.g.api!='vulkan' else (1<<24)   # disable cull
        a['h']=s.handles[mesh_ids]; d=s.g.dev; raw=np.frombuffer(a.tobytes(),np.uint8).copy()
        if s.n!=n:
            s.n=n; s.inst=d.create_buffer(size=n*64,struct_size=64,usage=BU.acceleration_structure_build_input|BU.shader_resource|BU.copy_destination,label='inst')
            s.bd=spy.AccelerationStructureBuildDesc({'inputs':[spy.AccelerationStructureBuildInputInstances({'instance_buffer':spy.BufferOffsetPair(s.inst,0),'instance_stride':64,'instance_count':n})],'flags':spy.AccelerationStructureBuildFlags.prefer_fast_trace})
            sz=d.get_acceleration_structure_sizes(s.bd); s.tscr=d.create_buffer(size=int(sz.scratch_size)+4096,usage=BU.unordered_access)
            s.tlas=d.create_acceleration_structure(kind=spy.AccelerationStructureKind.top_level,size=sz.acceleration_structure_size)
        s.inst.copy_from_numpy(raw)
        e=d.create_command_encoder(); e.build_acceleration_structure(s.bd,s.tlas,None,spy.BufferOffsetPair(s.tscr,0)); d.submit_command_buffer(e.finish())
        return s.tlas
