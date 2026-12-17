"""Train and compare controller policies and hazard-selection ablation."""
from pathlib import Path
import sys, json,csv
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
from lander import *
from train import train,tune_baseline
from reference import *
def summary(result,mask):
    success=result['success'][0,mask]
    def mean(k,selection=None):
        d=result[k][0,mask]
        if selection is not None: d=d[selection]
        return float(np.mean(d)) if len(d) else None
    return dict(n=len(success),successes=int(success.sum()),success_rate=float(success.mean()),
       crash_rate=mean('crash'),timeout_rate=mean('timeout'),mean_time=mean('time'),
       mean_fuel_all=mean('fuel_used'),mean_fuel_success=mean('fuel_used',success),
       mean_position_error_success=mean('position_error',success),
       mean_touchdown_speed_success=mean('touchdown_speed',success),
       mean_touchdown_angle_success=mean('touchdown_angle',success),mean_shaped_reward=mean('score'),
       unsafe_contact_rate=mean('unsafe_contact'),safe_target_rate=mean('safe_target'))
def main():
    output=ROOT/'results';output.mkdir(exist_ok=True)
    base=tune_baseline(); shaped,h1=train('shaped',seed=21,initial=base)
    naive,h2=train('naive',seed=21,initial=base)
    policies={'PID baseline':(base,'nearest'),'RL shaped':(shaped,'nearest'),'RL naive bonus':(naive,'nearest'),
              'RL fixed target':(shaped,'fixed')}
    test=make_cases(400,20261218);metrics={};records=[]
    for name,(policy,mode) in policies.items():
        o=rollout(policy,test,'shaped',target_mode=mode)
        metrics[name]={g:summary(o,np.ones(400,bool) if g=='all' else ~test.safe[:,1] if g=='center blocked' else test.name==g)
                       for g in ['all','nominal','mass variation','wind','combined','center blocked']}
        print(name,metrics[name]['all'],flush=True)
        for j in range(400):
            records.append({'controller':name,'case':j,'scenario':test.name[j],
               'mass_multiplier':test.mass[j],'wind_bias':test.wind[j],
               'safe_left':int(test.safe[j,0]),'safe_center':int(test.safe[j,1]),'safe_right':int(test.safe[j,2]),
               'target_x':float(test.target[j] if mode=='nearest' else 0),
               **{k:float(v[0,j]) for k,v in o.items()}})
    demos={}
    for idx,g in enumerate(['nominal','mass variation','wind','combined']):
        # First seed in the deterministic sequence that has an unsafe center, for the combined hazard example.
        seed=314159+idx
        c=make_cases(1,seed,g)
        if g=='combined':
            while c.safe[0,1]: seed+=1; c=make_cases(1,seed,g)
        demos[g]={}
        for name,(policy,mode) in policies.items():
            o=rollout(policy,c,'shaped',record=True,target_mode=mode)
            demos[g][name]={'trace':o['trace'][:,0,:].round(6).tolist(),'dt':DT,'mass':float(c.mass[0]),
               'wind':float(c.wind[0]),'phase':float(c.phase[0]),'seed':seed,'target':float(c.target[0] if mode=='nearest' else 0),
               'safe':c.safe[0].tolist(),'success':bool(o['success'][0,0]),'crash':bool(o['crash'][0,0]),
               'timeout':bool(o['timeout'][0,0]),'unsafe_contact':bool(o['unsafe_contact'][0,0])}
    payload={'parameters':{k:v[0].tolist() for k,v in policies.items()},'parameter_names':PARAM_NAMES,
             'history':{'shaped':h1,'naive':h2},'metrics':metrics,'demos':demos,'test_seed':20261218,
             'reference':{'height_ft':NASA_HEIGHT_FT,'width_ft':NASA_WIDTH_FT,'dry_weight_lb':NASA_DRY_WEIGHT_LB,
               'propellant_70s_lb':NASA_70S_PROP_LB,'hd4_thrust_lbf':NASA_HD4_THRUST_LBF,
               'illustrative_propellant_lb':ASSUMED_REF_PROP_LB,'thrust_ratio':THRUST_RATIO,'length_m':LENGTH_M,
               'time_s':TIME_S,'velocity_ms':VELOCITY_MS,'sources':SOURCES}}
    (output/'experiment.json').write_text(json.dumps(payload,indent=2))
    with (output/'evaluation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
if __name__=='__main__':main()
