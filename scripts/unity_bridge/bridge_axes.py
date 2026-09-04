"""
The one place that knows how Unity's axes become Unreal's.

DERIVED BY MEASUREMENT, NOT BY ASSUMPTION.

`GlbWriter` negates Z on the way out, because glTF is right-handed and Unity is left-handed.
Unreal's glTF importer then applies its own conversion on the way in. Reasoning about the
composition of those two on paper is exactly how a world ends up mirrored, so the mapping was
read off the imported assets instead:

    Arch, as written to the glb:   x [-166.3, -94.3]   y [19.0, 65.3]   z [-19.5, 105.3]
    Arch, as measured in Unreal:   X [-166.3, -94.3]   Y [-19.5, 105.3] Z [19.0, 65.3]

    => UE_X = glTF_x,  UE_Y = glTF_z,  UE_Z = glTF_y
    and glTF_z = -Unity_z, so:

        UE_X =  Unity_x
        UE_Y = -Unity_z          <-- the sign that was wrong
        UE_Z =  Unity_y

The missing minus put every camera and every one of fourteen thousand scatter instances on
the mirrored side of the island. On a roughly symmetric island that still looks like trees on
land from the air, which is why it survived a render: it only became obvious in the cove
framing, where the camera ended up inside the far wall.

Everything that converts a Unity coordinate for Unreal imports this. Two copies of this
formula is how the project got a free-standing column of rock in the middle of its pool.
"""

M = 100.0   # metres -> Unreal centimetres


def unity_to_ue(x, y, z):
    """Unity metres (x right, y up, z forward) -> Unreal centimetres (X, Y, Z)."""
    return (x * M, -z * M, y * M)


def unity_to_ue_vec(v):
    """Same, for a 3-tuple in Unity's (x, y, z) order."""
    return unity_to_ue(v[0], v[1], v[2])
