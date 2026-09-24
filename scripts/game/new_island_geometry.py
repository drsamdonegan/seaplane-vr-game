"""Deterministic island_02 blockout geometry in Unreal-local metres, independent of Blender."""
import math


def profile(p, theta):
    t = p["terrain"]
    phase = p["seed"] * math.pi / 180
    c, s = math.cos(theta), math.sin(theta)
    ri = 1 / math.sqrt((c/t["inner_radii_m"][0])**2 + (s/t["inner_radii_m"][1])**2)
    ro = 1 / math.sqrt((c/t["outer_radii_m"][0])**2 + (s/t["outer_radii_m"][1])**2)
    ri *= 1 + t["inner_variation"][0]*math.sin(3*theta+phase) + t["inner_variation"][1]*math.cos(5*theta-phase)
    ro *= 1 + t["outer_variation"][0]*math.sin(3*theta-phase) + t["outer_variation"][1]*math.sin(7*theta+phase)
    peak = (theta-math.radians(t["peak_angle_deg"]))/math.radians(t["peak_width_deg"])
    height = t["cliff_height_m"] + t["height_variation_m"][0]*math.sin(2*theta+phase) + t["height_variation_m"][1]*math.cos(5*theta) + t["peak_add_height_m"]*math.exp(-peak*peak)
    beach = math.exp(-((theta-math.radians(t["beach_angle_deg"]))/math.radians(t["beach_width_deg"]))**4)
    shore = t["other_shore_width_m"] + (t["beach_width_m"]-t["other_shore_width_m"])*beach
    values = []
    for r in t["cross_section"]:
        kind, value = r["radius"], r["value"]
        if kind == "inner_scaled": radius = ri*value
        elif kind == "outer_scaled": radius = ro*value
        elif kind == "shore_offset": radius = ri+shore+value
        elif kind == "plateau_mid": radius = (ri+shore+24)*(1-value)+ro*0.92*value
        else: raise ValueError(kind)
        z = r["z_m"] if "z_m" in r else height*r["height_fraction"]
        values.append((radius*c, radius*s, z))
    if any(math.hypot(*values[i][:2]) >= math.hypot(*values[i+1][:2]) for i in range(len(values)-1)):
        raise ValueError("Cross section folds back")
    return values


def sector(p, index):
    t=p["terrain"]
    start=math.radians(-90+t["entrance_half_angle_deg"])
    span=math.radians(360-2*t["entrance_half_angle_deg"])
    n=t["steps_per_sector"]; width=len(t["cross_section"])
    vertices=[]; faces=[]; roles=[]
    for i in range(n+1): vertices.extend(profile(p,start+span*(index+i/n)/t["sectors"]))
    for i in range(n):
        for j in range(width-1):
            a=i*width+j; b=a+1; c=a+width; d=c+1
            faces.extend([(a,b,d),(a,d,c)])
            roles.extend([t["cross_section"][j]["material"]]*2)
    # Close every sector below the seabed; adjacent seams share exact top profiles.
    boundary=[j for j in range(width)] + [i*width+width-1 for i in range(1,n+1)] + [n*width+j for j in range(width-2,-1,-1)] + [i*width for i in range(n-1,0,-1)]
    lower=[]
    for k in boundary:
        lower.append(len(vertices)); x,y,z=vertices[k]; vertices.append((x,y,t["bottom_z_m"]))
    for i,a in enumerate(boundary):
        j=(i+1)%len(boundary);b=boundary[j];c=lower[i];d=lower[j]
        faces.extend([(b,a,c),(b,c,d)]);roles.extend(["rock"]*2)
    # The boundary is a simple strip; triangulate the underside by its angular/radial pairs.
    bottom_start=len(vertices)
    for v in vertices[:(n+1)*width]:vertices.append((v[0],v[1],t["bottom_z_m"]))
    # Reuse boundary vertices so the solid is welded after authoring.
    for i in range(n):
        for j in range(width-1):
            a=bottom_start+i*width+j;b=a+1;c=a+width;d=c+1
            faces.extend([(a,d,b),(a,c,d)]);roles.extend(["rock"]*2)
    return vertices,faces,roles


def floor(p):
    t=p["terrain"];n=t["floor_segments"]
    vertices=[(0,0,t["floor_centre_z_m"])];faces=[]
    for i in range(n):
        theta=2*math.pi*i/n;x,y,_=profile(p,theta)[0]
        factor=t["floor_radius_scale"]/t["cross_section"][0]["value"]
        vertices.append((x*factor,y*factor,t["floor_edge_z_m"]))
    for i in range(n):faces.append((0,1+i,1+(i+1)%n))
    bottom=len(vertices);vertices.append((0,0,t["bottom_z_m"]))
    for i in range(n):
        a=1+i;b=1+(i+1)%n
        faces.append((a,b,bottom))
    return vertices,faces,["seabed"]*len(faces)
