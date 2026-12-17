import sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from lander import BASE, PAD, make_cases, rollout, control, DT, STEPS
from train import train

class LanderTests(unittest.TestCase):
    def test_cases_reproducible(self):
        a,b=make_cases(40,11),make_cases(40,11)
        np.testing.assert_array_equal(a.state,b.state)
        np.testing.assert_array_equal(a.wind,b.wind)
        self.assertEqual(set(a.name),{'nominal','mass variation','wind','combined'})
    def test_bounds_and_shapes(self):
        c=make_cases(16,2)
        before=c.state.copy()
        out=rollout(np.stack([BASE,BASE]),c)
        self.assertEqual(out['success'].shape,(2,16))
        self.assertTrue(np.all(out['success'].astype(int)+out['crash']+out['timeout']==1))
        self.assertTrue(np.all((out['fuel_used']>=0)&(out['fuel_used']<=1)))
        np.testing.assert_array_equal(c.state,before)
        np.testing.assert_array_equal(out['score'][0],out['score'][1])
    def test_control_bounds(self):
        c=make_cases(20,41)
        throttle,torque=control(c.state,np.zeros((20,2)),np.tile(BASE,(20,1)),c.target)
        self.assertTrue(np.all((throttle>=0)&(throttle<=1)))
        self.assertTrue(np.all(np.abs(torque)<=3.5))
    def test_replay_consistency(self):
        import json
        data=json.loads((ROOT/'results/experiment.json').read_text())
        for name, params in data['parameters'].items():
            for i,scenario in enumerate(['nominal','mass variation','wind','combined']):
                d=data['demos'][scenario][name]
                c=make_cases(1,d['seed'],scenario)
                mode='fixed' if name=='RL fixed target' else 'nearest'
                result=rollout(params,c,record=True,target_mode=mode)
                np.testing.assert_allclose(result['trace'][:,0,:],d['trace'],atol=1e-5)
                self.assertEqual(bool(result['success'][0,0]),d['success'])
                if d['success']:
                    final=result['trace'][-1,0]
                    self.assertLessEqual(abs(final[0]-d["target"]),PAD)
                    self.assertEqual(final[1],0)
                    self.assertLessEqual(abs(final[3]),.62)
    def test_terrain_selection_and_fixed_ablation(self):
        c=make_cases(40,12)
        self.assertTrue(np.all(c.safe.any(axis=1)))
        a=rollout(BASE,c,target_mode='nearest')
        b=rollout(BASE,c,target_mode='fixed')
        self.assertTrue(np.all(a['safe_target']))
        np.testing.assert_array_equal(b['safe_target'][0],c.safe[:,1])
    def test_training_determinism(self):
        from contextlib import redirect_stdout
        import io
        with redirect_stdout(io.StringIO()):
            a,_=train('shaped',seed=12,iterations=2,population=8,n_cases=6)
            b,_=train('shaped',seed=12,iterations=2,population=8,n_cases=6)
        np.testing.assert_array_equal(a,b)

if __name__=='__main__':unittest.main()
