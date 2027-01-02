"""Opt-in design study on top of the original imported V113 action.
Call correct_lift after evaluating each original pose, never cumulatively.
Both grip sockets move together in depth. Neither rig nor GLB is rewritten.
"""
import math
from mathutils import Quaternion, Vector
def strength(frame):
    def ease(t):
        t=max(0.,min(1.,t))
        return t*t*(3.-2.*t)
    return ease((frame-4)/12)*ease((38-frame)/13)
def correct_lift(rig,frame):
    weight=strength(frame)
    if not weight:return
    q=rig.matrix_world.to_quaternion().inverted()
    shift=q@Vector((0,-.099*weight,0))
    axis=q@Vector((0,0,1))
    for side,sign in [('L',1),('R',-1)]:
        chain=[rig.pose.bones[name+'.'+side] for name in ('shoulder','upper_arm','forearm','hand')]
        root,start,hinge,tip=[b.head.copy() for b in chain]
        advance=Quaternion(axis,math.radians(-sign*12*weight))
        new_start=root + advance@(start-root)
        goal=tip+shift
        target=goal-new_start
        upper,lower=hinge-start,tip-hinge
        if target.length >= upper.length+lower.length:
            raise ValueError(f'Unreachable wrist on {side} at frame {frame}')
        # Rotate the elbow plane by the shortest arc to the new target.
        along=target.normalized()
        pole=(tip-start).rotation_difference(target)@upper
        pole=(pole-along*pole.dot(along)).normalized()
        t=(target.length_squared+upper.length_squared-lower.length_squared)/(2*target.length)
        elbow=new_start+along*t+pole*math.sqrt(max(0,upper.length_squared-t*t))
        turn=[advance,upper.rotation_difference(elbow-new_start),
              lower.rotation_difference(goal-elbow),Quaternion()]
        parent=Quaternion()
        for b,change in zip(chain,turn):
            world=b.matrix.to_quaternion()
            local=world.inverted()@parent.inverted()@change@world
            b.rotation_quaternion=(b.rotation_quaternion@local).normalized()
            parent=change
