"""Independent rigid-body diagnostic using current saved production force inputs."""
from pathlib import Path
import ctypes as C, json, math
import numpy as np
from scipy.spatial.transform import Rotation
H=Path(__file__).parent
DLL=C.CDLL(str(H/'build/predict.dll'));PTR=C.POINTER(C.c_double)
DLL.Create.argtypes=[PTR];DLL.Create.restype=C.c_void_p
DLL.Destroy.argtypes=[C.c_void_p]
DLL.Step.argtypes=[C.c_void_p,C.c_double,C.c_int,C.c_double,C.c_double,C.c_double,C.c_double,PTR];DLL.Step.restype=C.c_int
class Model:
    def __init__(self,initial):
        a=np.ascontiguousarray(initial,dtype='float64');self.handle=DLL.Create(a.ctypes.data_as(PTR));assert self.handle
        self.value=np.zeros(19);self.value[:len(a)]=a
    def step(self,dt,engine,yaw,throttle=0,pitch=0,roll=0):
        result=DLL.Step(self.handle,dt,int(engine),yaw,throttle,pitch,roll,self.value.ctypes.data_as(PTR))
        if result:raise RuntimeError('Diagnostic step failed '+str(result))
        return self.value
    def close(self):
        if self.handle:DLL.Destroy(self.handle);self.handle=None
def initial(before):
    t=before['telemetry'];a=np.zeros(15);a[2]=before['position_cm'][2]/100
    a[3:7]=Rotation.from_euler('ZYX',[t['heading_deg'],-t['pitch_deg'],-t['roll_deg']],degrees=True).as_quat()
    a[7:10]=np.array(before['velocity_cm_s'])/100;a[12]=math.radians(before['yaw_rate_deg_s']);a[13]=t['engine_rpm'];a[14]=t['engine_mode']
    return a
def heading(values):
    q=np.asarray(values)[...,3:7];x,y,z,w=np.moveaxis(q,-1,0)
    return np.degrees(np.arctan2(2*(w*z+x*y),1-2*(y*y+z*z)))
