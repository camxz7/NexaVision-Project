"""Validación conservadora de puntos normalizados, independiente del modelo."""
import math

def visible(p):
    return isinstance(p,(list,tuple)) and len(p)>=3 and all(isinstance(v,(int,float)) and math.isfinite(v) for v in p[:3]) and 0<=p[0]<=1 and 0<=p[1]<=1 and .5<p[2]<=1

def valid_hand(p):
    return len(p)==21 and all(visible(p[i]) for i in (0,5,9,13,17))

def valid_gesture(p, name, score):
    return name if valid_hand(p) and all(map(visible,p)) and isinstance(score,(int,float)) and .75<=score<=1 and name in {'Closed_Fist','Open_Palm','Pointing_Up','Thumb_Down','Thumb_Up','Victory','ILoveYou'} else ''
