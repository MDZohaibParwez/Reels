"""cropkf.py - keyframed crop for assemble.py (2026-12-16): kf([(t, x), ...], w=608, h=1080) -> crop string that glides between x positions\n(t = seconds inside the piece). For action shots (person + animal, 2 people, whip pans) where face tracking alone cuts off the second subject."""
def kf(pts,w=608,h=1080,y=0):
    """pts [(t,x)] piecewise-linear crop x"""
    e=str(pts[-1][1])
    for (t0,x0),(t1,x1) in list(zip(pts,pts[1:]))[::-1]:
        e=f"if(lt(t,{t1}),{x0}+({x1}-{x0})*(t-{t0})/({t1}-{t0}),{e})"
    if len(pts)>1: e=f"if(lt(t,{pts[0][0]}),{pts[0][1]},{e})"
    return f"{w}:{h}:'{e}':{y}"
