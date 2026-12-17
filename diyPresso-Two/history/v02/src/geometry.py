"""Nominal contact geometry for assembly review only, not a catalogue of production hardware."""
import math
import FreeCAD as App
import Part
from parts import box, cylinder as cyl, V, prism
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
NX,NY,NZ=(-1,0,0),(0,-1,0),(0,0,-1)


def pt(a,axis,t):return tuple(V(*a)+V(*axis)*t)


def pin(d,a,axis,length):return Part.makeCylinder(d/2,length,V(*a),V(*axis))


def rod(d,a,b):
    v=V(*b)-V(*a)
    return Part.makeCylinder(d/2,v.Length,V(*a),v)


def hexagon(flat,h,p,axis):
    pts=[(flat/math.sqrt(3)*math.cos(i*math.pi/3),flat/math.sqrt(3)*math.sin(i*math.pi/3),0) for i in range(6)]
    shape=prism(pts,(0,0,h));shape.Placement=App.Placement(V(*p),App.Rotation(V(0,0,1),V(*axis)))
    return shape


def ring(d,bore,h,p,axis=Z,hexnut=False):
    body=hexagon(d,h,p,axis) if hexnut else pin(d,p,axis,h)
    return body.cut(pin(bore,pt(p,axis,-.5),axis,h+1))


def screw(d,length,p,axis):
    # p = seat under head, positive axis into joint. No thread depiction.
    h=d*.6
    head=pin(d*1.82,pt(p,axis,-h),axis,h).cut(hexagon(d*.64,h*.6,pt(p,axis,-h-.1),axis))
    return head.fuse(pin(d,p,axis,length))


def holes(s,pts,d,length,axis=Z):
    if not pts:return s
    return s.cut(Part.makeCompound([pin(d,p,axis,length) for p in pts]))


def tnut(p,axis,rail,depth=2):
    # Rear of nominal 6 mm slot lips. Small rectangular insert approximates a T nut.
    size=tuple(2 if a else (10 if r else 8.8) for a,r in zip(axis,rail))
    return box(size,pt(p,axis,depth+3)).cut(pin(4,pt(p,axis,depth+1),axis,4))


def orient(s):
    # Plane tangent to the 50 mm diagonal beam: spine (y,z)=(-164,304).
    u=10/math.sqrt(2)
    s.rotate(V(),V(1,0,0),45);s.translate(V(0,-164-u,304+u));return s


def eye_bracket(axis,origin,outer,bore,height,tab,sign):
    # Rubber support with one foot and a through eye coaxial with the pump stub.
    x,y,z=origin; along=tuple(a*sign for a in axis)
    eye=cyl(outer,6,origin,axis)
    web=box((6,outer,height) if axis==X else (outer,6,height),(x,y,z-height/2))
    foot=box((tab,outer,4) if axis==X else (outer,tab,4),pt((x,y,z-height+2),along,tab/2-3))
    bolt=pt((x,y,z-height),along,tab-10)
    shape=web.fuse(eye).fuse(foot).removeSplitter()
    shape=shape.cut(cyl(bore,10,origin,axis)).cut(cyl(4.4,10,bolt))
    return shape,bolt
