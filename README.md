# MORPHEUS — Autonomous Precision Landing and Hazard Avoidance Lab

Independent educational engineering study — Akshar Barot. Inspired by NASA's physical Morpheus Vertical Testbed and its ALHAT (Autonomous Landing and Hazard Avoidance Technology) research. This is **not** NASA's simulation or actual flight software, a NASA partnership, or a hardware control package.

## Interactive landing lab

[Open the browser-based landing lab](https://aksharbarot25.github.io/NASA-Morpheus-Autonomous-Landing/) after GitHub Pages deployment. No installation is required. The demo contains recorded model results and replays; it does not control physical hardware.

- [Engineering report (PDF)](Morpheus_Engineering_Report.pdf)
- [Editable calculations (Excel)](Morpheus_Landing_Calculations.xlsx)
- [Matched controller comparison data (CSV)](results/evaluation.csv)

## Run the project yourself

Extract the project package. Open `Morpheus_Landing_Lab.html` in a browser to inspect fixed recorded replays and the evaluated outcomes.

From the project folder in Windows PowerShell (Python 3.10+):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_experiment.py
.\.venv\Scripts\python.exe build_dashboard.py
.\.venv\Scripts\python.exe make_figures.py
.\.venv\Scripts\python.exe make_report.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

On macOS/Linux use `python3 -m venv .venv`, then `.venv/bin/python` instead of the Windows executable. NumPy is required for simulation and optimization; Matplotlib and ReportLab generate figures and the technical report. Excel exposes one editable trajectory; it does not train the policy.

## Physical vehicle reference

NASA developed Morpheus to test vertical takeoff and powered descent, with a liquid-oxygen/methane engine and autonomous landing-site sensing. The archived Morpheus 1.5 presentation lists an approximate height of 9 ft, width of 10 ft, dry weight of 2,245 lb, a 1,700 lb propellant allocation for a 70-second mission, and historical HD4 engine thrust of 4,400 lbf.

In the toy simulation, the published width gives an illustrative length scale of 3.048 m. A dimensionless maximum acceleration ratio of 1.42165 is derived from the archived 4,400 lbf figure divided by an **assumed** reference weight of 3,095 lb (dry weight plus half of the archived 70-second propellant allocation). The assumed partial load is not measured flight telemetry. Model time is nondimensional; sqrt(length/9.80665) gives an illustrative time scale of 0.5575 s. Results below remain in model units, not actual vehicle time, velocity or fuel. NASA's real mass history, thrust vector actuation, flight envelope, fluids, sensing and landing dynamics are not reproduced.

## Method
- Plant: abstract planar state with horizontal and vertical position, velocity, attitude, angular rate and remaining fuel proxy; bounded command, gravity, wind, drag and fixed mass.
- Synthetic candidate landing sites at positions -2, 0 and +2. Each has a generated safe/unsafe flag. At least one site is safe. Hazard-aware controllers choose the nearest safe candidate. This uses perfect synthetic classifications, not real lidar, imaging or a learned terrain detector.
- Cascaded PID-family feedback tuned on a 108-gain development grid. CEM policy search samples gains, evaluates episode returns and updates the sampling distribution toward high-performing candidates. It is not PPO or a neural network.
- Compare four modes: tuned PID, shaped CEM policy, naive CEM policy, shaped policy with fixed center target. The fixed-target ablation holds the learned controller constant and removes site selection.
- Shaped reward: progress, time/fuel cost, successful contact bonus, failure/timeout penalty. Naive reward: slow upright flight bonus each step; it may encourage hovering.
- 28 iterations with 48 candidates and 24 training cases per iteration. Same training seed (21) for both objectives, with separate development scenarios. 400 matched held-out cases from seed 20261218, 100 per physical condition; terrain is independently generated.

## Measured results from this executed model

| Controller | Safe landings | Failure | Timeout | Mean model time | Mean fuel proxy | Unsafe-site contact |
|---|---:|---:|---:|---:|---:|---:|
| Tuned PID | 96.25% | 3.75% | 0.00% | 6.15 | 20.75% | 0.00% |
| Shaped RL | 99.00% | 1.00% | 0.00% | 5.07 | 16.67% | 0.00% |
| Naive RL | 86.25% | 0.25% | 13.50% | 8.89 | 29.87% | 0.00% |
| Shaped RL, fixed target | 68.50% | 31.50% | 0.00% | 5.16 | 17.03% | 31.50% |

396/400 safe landings with shaped search vs 385/400 tuned PID: +2.75 percentage points. Average normalized fuel proxy use decreased ~19.7% across all attempts, while the mean model duration decreased ~17.6%. The shaped policy's fixed-target ablation made 126 unsafe-site contacts, versus zero with site selection. In 126 center-blocked cases, the shaped hazard-aware policy landed safely in 122 cases (96.83%), whereas fixed-center policy succeeded in none. The naive bonus policy timed out 54 times. All these results apply to this model only.

## Limitations
The 2D model intentionally omits real 6-DOF dynamics, slosh, complex aerodynamics, throttle envelope timing, sensor noise, hardware actuation and landing-leg dynamics. The illustrative scale is from historical published dimensions and an assumed partial propellant load; not a reconstructed NASA landing state. Terrain flags are synthetic and fully observed. No real data is used to train or validate controllers. One optimization run per objective limits broader conclusions. All recorded replays use independent seeds; the combined example selects the first generated case with center blocked, without selecting based on outcome.

## Files
- `src/reference.py`: citations, vehicle reference and illustrative scaling
- `src/lander.py`: synthetic terrain, model and control
- `src/train.py`: development baseline grid and CEM gain search
- `run_experiment.py`: train, evaluate, and save records/traces
- `results/evaluation.csv`: 1,600 matched comparison observations
- `results/experiment.json`: metrics, parameters, reference constants, replays and learning history
- `Morpheus_Landing_Lab.html`: offline dashboard; `index.html` is an identical copy for GitHub Pages
- `Morpheus_Technical_Report.pdf`: portfolio report
- `Morpheus_Landing_Calculations.xlsx`: live editable Excel trajectory and recorded results (when included)
- `tests/`: automated Python checks and dashboard mock-DOM smoke test
- `make_figures.py`, `make_report.py`, `build_dashboard.py`: regenerate project visuals

## NASA references
1. [Morpheus 1.5 Vertical Testbed, archived vehicle specifications (slide 37)](https://ntrs.nasa.gov/api/citations/20140001486/downloads/20140001486.pdf#page=37)
2. [NASA TechPort: Morpheus VTB/ALHAT project 10686](https://techport.nasa.gov/projects/10686)
3. [NASA prototype flight-test summary](https://www.nasa.gov/technology/morpheus-team-completes-alhat-system-tests-on-prototype-lander/)
4. [Design and Analysis of Morpheus Lander Flight Control System (NTRS 20140008284)](https://ntrs.nasa.gov/citations/20140008284)
