"""Independent dimensionless Morpheus-inspired educational lander; not NASA flight software."""
from reference import THRUST_RATIO
from dataclasses import dataclass
import numpy as np

DT = .06
STEPS = 420
G = 1.0
THRUST = THRUST_RATIO
PAD = .48
SITES = np.array([-2.0,0.0,2.0])
# x, y, vx, vy, angle, angular rate, remaining propellant proxy
PARAM_NAMES = ["position gain", "horizontal speed gain", "vertical speed gain",
               "descent envelope", "maximum descent speed", "touchdown speed target",
               "attitude gain", "attitude damping", "horizontal integral gain",
               "vertical integral gain"]
BASE = np.array([.58,1.45,1.75,.72,2.1,.31,5.0,3.1,.015,.10])
LOW = np.array([.12,.45,.65,.20,.60,.00,1.8,.9,0.,0.])
HIGH = np.array([1.25,3.1,4.0,1.5,3.0,.58,9.0,5.0,.22,.65])
SCALE = np.array([.16,.35,.45,.22,.35,.11,1.1,.65,.04,.12])

@dataclass
class Cases:
    state: np.ndarray
    mass: np.ndarray
    wind: np.ndarray
    phase: np.ndarray
    name: np.ndarray
    safe: np.ndarray
    target: np.ndarray

def make_cases(n, seed, group="mixed"):
    rng = np.random.default_rng(seed)
    if group == "mixed":
        names = np.resize(np.array(["nominal","mass variation","wind","combined"]),n)
        rng.shuffle(names)
    else:
        names = np.full(n,group)
    mass = np.where(np.isin(names,["mass variation","combined"]),rng.uniform(.90,1.10,n),1.0)
    wind = np.where(np.isin(names,["wind","combined"]),rng.uniform(-.085,.085,n),0.0)
    state = np.column_stack([rng.uniform(-2.5,2.5,n),rng.uniform(3.0,6.0,n),
                             rng.uniform(-.28,.28,n),rng.uniform(-.65,-.15,n),
                             rng.uniform(-.14,.14,n),rng.uniform(-.10,.10,n),np.ones(n)])
    phase=rng.uniform(0,2*np.pi,n)
    safe=rng.random((n,3))>.35
    # synthetic terrain always has at least one safe candidate.
    empty=~safe.any(axis=1)
    safe[empty,1]=True
    target=SITES[np.argmin(np.where(safe,np.abs(state[:,0,None]-SITES),np.inf),axis=1)]
    return Cases(state,mass,wind,phase,names,safe,target)

def control(state, integ, p,target):
    x,y,vx,vy,theta,omega,fuel = state.T
    kx,kvx,kvy,kbrake,vmax,vmin,kang,kd,kix,kiy = p.T
    vx_goal = np.clip(-kx*(x-target),-1.65,1.65)
    vy_goal = -np.minimum(vmax,np.sqrt(np.maximum(0,2*kbrake*y))+vmin*.25)
    # soften the final descent to a finite touchdown speed
    vy_goal = np.maximum(vy_goal, -vmin - 1.2*np.maximum(y,0))
    errx, erry = vx_goal-vx, vy_goal-vy
    integ[:,0] = np.clip(integ[:,0] + DT*errx,-2.5,2.5)
    integ[:,1] = np.clip(integ[:,1] + DT*erry,-2.5,2.5)
    ax = np.clip(kvx*errx+kix*integ[:,0],-1.1,1.1)
    ay = np.clip(kvy*erry+kiy*integ[:,1]+G,.05,2.8)
    desired = np.clip(np.arctan2(ax,ay),-.55,.55)
    throttle = np.clip(np.hypot(ax,ay)/THRUST,0,1)
    torque = np.clip(kang*(desired-theta)-kd*omega,-3.5,3.5)
    return throttle,torque

def rollout(params, cases, reward="shaped", record=False, target_mode="nearest"):
    """Evaluate every candidate against identical cases; returns arrays [candidate,case]."""
    params = np.atleast_2d(params)
    m,n = len(params),len(cases.state)
    s = np.tile(cases.state,(m,1)).astype(float)
    p = np.repeat(params,n,axis=0)
    mass,wind,phase = (np.tile(v,m) for v in (cases.mass,cases.wind,cases.phase))
    N = len(s)
    safe=np.tile(cases.safe,(m,1))
    target=np.tile(cases.target if target_mode=="nearest" else np.zeros(n),m)
    safe_target=safe[np.arange(N),np.argmin(np.abs(target[:,None]-SITES),axis=1)]
    unsafe_contact=np.zeros(N,bool)
    alive = np.ones(N,bool); success=np.zeros(N,bool); crashed=np.zeros(N,bool)
    integ=np.zeros((N,2)); score=np.zeros(N); elapsed=np.zeros(N)
    impulse=np.zeros(N); prev_potential=-3*np.abs(s[:,0]-target)-2*s[:,1]-.5*np.abs(s[:,3])
    traces=[s.copy()] if record else None
    action_trace=[]
    for t in range(STEPS):
        throttle,torque=control(s,integ,p,target)
        throttle=np.where((s[:,6]>0)&alive,throttle,0)
        torque=np.where(alive,torque,0)
        x,y,vx,vy,theta,omega,fuel=s.T
        gust=wind*(1+.5*np.sin(.7*t*DT+phase))
        ax=THRUST*throttle/mass*np.sin(theta)+gust-.035*vx
        ay=THRUST*throttle/mass*np.cos(theta)-G-.035*vy
        alpha=torque/mass-.18*omega
        nxt=s.copy()
        nxt[:,2]=vx+DT*ax; nxt[:,3]=vy+DT*ay
        nxt[:,5]=omega+DT*alpha
        nxt[:,4]=theta+DT*nxt[:,5]
        nxt[:,0]=x+DT*nxt[:,2]; nxt[:,1]=y+DT*nxt[:,3]
        nxt[:,6]=np.maximum(0,fuel-DT*.047*throttle)
        old_alive=alive.copy()
        s[alive]=nxt[alive]
        elapsed+=DT*old_alive
        impulse+=DT*throttle*old_alive
        ground=(s[:,1]<=0)&old_alive
        hit_unsafe=ground&np.any((np.abs(s[:,0,None]-SITES)<=PAD)&~safe,axis=1)
        unsafe_contact|=hit_unsafe
        ok=ground&safe_target&(np.abs(s[:,0]-target)<=PAD)&(np.abs(s[:,2])<=.48)&(np.abs(s[:,3])<=.62)&(np.abs(s[:,4])<=.16)&(np.abs(s[:,5])<=.55)
        out=old_alive&((np.abs(s[:,0])>10)|(s[:,1]>21)|(np.abs(s[:,4])>1.4))
        fail=(ground&~ok)|out
        success|=ok; crashed|=fail
        s[ground,1]=0
        potential=-3*np.abs(s[:,0]-target)-2*s[:,1]-.5*np.abs(s[:,3])
        if reward=="shaped":
            step=potential-prev_potential-.10*throttle-.055
        elif reward=="naive":
            # Per-step bonus can favor remaining airborne: intentionally flawed objective.
            step=1.0*((np.abs(s[:,3])<.5)&(np.abs(s[:,4])<.20))-.05*throttle
        else:
            raise ValueError(reward)
        score+=old_alive*step+45*ok-45*fail
        prev_potential=potential
        alive&=~(ground|out)
        if record:
            traces.append(s.copy()); action_trace.append(np.column_stack([throttle,torque]))
        if not alive.any(): break
    score-=25*alive if reward=="shaped" else 0
    shape=(m,n)
    res={"score":score.reshape(shape),"success":success.reshape(shape),
         "crash":crashed.reshape(shape),"timeout":alive.reshape(shape),
         "time":elapsed.reshape(shape),"fuel_used":(1-s[:,6]).reshape(shape),
         "throttle_integral":impulse.reshape(shape),"position_error":np.abs(s[:,0]-target).reshape(shape),
         "unsafe_contact":unsafe_contact.reshape(shape),"safe_target":safe_target.reshape(shape),
         "touchdown_speed":np.hypot(s[:,2],s[:,3]).reshape(shape),
         "touchdown_angle":np.abs(s[:,4]).reshape(shape)}
    if record:
        res["trace"]=np.array(traces)
        res["actions"]=np.array(action_trace)
    return res
