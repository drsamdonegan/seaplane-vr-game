"""Independent semantic [pitch,yaw,roll] validation, without Unreal constructors."""
import math

CONTRACT = "unreal-pitch-yaw-roll-explicit-keywords-independent-axes-v1"


def require(ok, message):
    if not ok: raise ValueError(message)


def finite(values, size):
    require(isinstance(values,(list,tuple)) and len(values)==size
            and all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in values),"Invalid finite pose values")


def quaternion(rotation_deg):
    """UE FRotator::Quaternion formula; result XYZW, not a Python Rotator call.

    Positive yaw turns +X to +Y; positive pitch turns +X to +Z; positive roll
    turns +Y to -Z. Source: UE5.8 UnrealMath.cpp FRotator::Quaternion.
    """
    finite(rotation_deg,3)
    pitch,yaw,roll=[math.radians(math.fmod(v,360.))/2 for v in rotation_deg]
    sp,sy,sr=math.sin(pitch),math.sin(yaw),math.sin(roll)
    cp,cy,cr=math.cos(pitch),math.cos(yaw),math.cos(roll)
    return [cr*sp*sy-sr*cp*cy,-cr*sp*cy-sr*cp*sy,cr*cp*sy-sr*sp*cy,cr*cp*cy+sr*sp*sy]


def axes(q):
    finite(q,4)
    require(abs(sum(v*v for v in q)-1)<1e-6,"Nonunit rigid orientation")
    x,y,z,w=q
    return [[1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y)],
            [2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x)],
            [2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y)]]


def verify(actual_q, rotation_deg, native_axes=None):
    expected_q=quaternion(rotation_deg)
    actual_axes,expected_axes=axes(actual_q),axes(expected_q)
    require(abs(abs(sum(a*b for a,b in zip(actual_q,expected_q)))-1)<1e-6,"Semantic pitch/yaw/roll quaternion differs")
    error=max(abs(a-b) for row,target in zip(actual_axes,expected_axes) for a,b in zip(row,target))
    require(error<1e-5,"Semantic forward/right/up axes differ")
    if native_axes is not None:
        require(len(native_axes)==3,"Native three-axis readback required")
        for row,target in zip(native_axes,expected_axes):
            finite(row,3)
            require(max(abs(a-b) for a,b in zip(row,target))<1e-5,"Native transformed basis differs from semantic axes")
    return {"contract":CONTRACT,"semantic_pitch_yaw_roll_deg":list(rotation_deg),"actual_quaternion_xyzw":list(actual_q),
            "expected_quaternion_xyzw":expected_q,"actual_basis_columns":actual_axes,"expected_basis_columns":expected_axes,
            "native_transformed_basis_columns":native_axes,"max_basis_error":error}
