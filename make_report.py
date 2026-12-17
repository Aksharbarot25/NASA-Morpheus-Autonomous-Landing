from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import json
ROOT=Path(__file__).resolve().parent;R=ROOT/'results';D=json.loads((R/'experiment.json').read_text())
c=canvas.Canvas(str(ROOT/'Morpheus_Technical_Report.pdf'),pagesize=letter);W,H=letter
navy=HexColor('#14263c');ink=HexColor('#23374c');muted=HexColor('#4e6378');teal=HexColor('#087f78');pale=HexColor('#eef5f6');line=HexColor('#cbd9e1')
def txt(x,y,t,size=11,color=ink,font='Helvetica'):
 c.setFont(font,size);c.setFillColor(color);c.drawString(x,y,t)
def para(x,y,t,width=528,size=10.5,leading=15,color=ink):
 st=ParagraphStyle('p',fontName='Helvetica',fontSize=size,leading=leading,textColor=color)
 p=Paragraph(t,st);_,h=p.wrap(width,1000);p.drawOn(c,x,y-h);return y-h
def top(title,sub):
 c.setFillColor(navy);c.rect(0,H-112,W,112,fill=1,stroke=0)
 txt(42,H-36,'MORPHEUS | PRECISION LANDING LAB',11,HexColor('#80e2d7'),'Helvetica-Bold')
 txt(42,H-66,title,24,white,'Helvetica-Bold');txt(42,H-88,sub,10,HexColor('#d0e0ed'))
def foot(p):
 c.setStrokeColor(line);c.line(42,38,570,38);txt(42,23,'Independent engineering portfolio study  |  Akshar Barot  |  December 2026',8.5,muted)
 c.setFont('Helvetica',9);c.setFillColor(muted);c.drawRightString(570,23,str(p)+' / 4')
def h(y,t):txt(42,y,t,15,navy,'Helvetica-Bold')
def img(path,x,y,w,h):c.drawImage(str(path),x,y,width=w,height=h,preserveAspectRatio=True,anchor='c',mask='auto')
def kpi(x,y,w,main,label):
 c.setFillColor(pale);c.roundRect(x,y,w,68,8,fill=1,stroke=0);txt(x+12,y+35,main,21,teal,'Helvetica-Bold');txt(x+12,y+14,label,9,muted)
top('Autonomous precision landing','NASA Morpheus-inspired control and synthetic hazard-selection experiment')
para(42,654,'<b>Research question.</b> Can a reward-optimized feedback policy improve a tuned conventional controller in an abstract terminal-descent problem, and can selecting a safe site from synthetic terrain reduce unsafe contact? The physical reference is NASA Morpheus, not its flight software.',528,11,16)
kpi(42,518,164,'99.0%','Shaped RL safe landings');kpi(224,518,164,'+2.75 pp','vs tuned PID');kpi(406,518,164,'19.7%','Less normalized fuel use')
h(492,'Safe landing across matched conditions')
img(R/'scenario_success.png',42,265,528,213)
para(42,253,'Each condition contains 100 paired, held-out cases. All policies encounter matched synthetic terrain. The fixed-target ablation uses the same shaped model but ignores terrain when selecting its landing target. This isolates a simulated site-selection effect.',528,10.5,15)
h(184,'Key result')
para(42,168,'The shaped policy achieved 396 of 400 safe landings, compared with 385 for tuned PID. Shaped policy mean model duration was 17.6% lower, and average normalized fuel proxy use was 19.7% lower across all attempts. These are results from the supplied educational model, not NASA flight-test data.',528,10.5,15)
foot(1);c.showPage()
top('From physical vehicle to toy model','Public NASA documentation and clearly labeled independent assumptions')
h(650,'Physical reference: NASA Morpheus 1.5')
para(42,632,'Morpheus was developed to test rocket-powered vertical takeoff and landing, including autonomous precision landing and hazard avoidance (ALHAT). The archived 1.5 specifications list the following historical configuration values [1]. The dimensions and propulsion reference inform scale, but do not reconstruct a particular NASA flight.',528,10.5,15)
# sources/assumptions table
rows=[('Approximate height','9 ft','NASA [1]'),('Approximate width','10 ft','NASA [1]'),('Dry weight','2,245 lb','NASA [1]'),('70-second propellant allocation','1,700 lb','NASA [1]'),('Historical HD4 thrust','4,400 lbf','NASA [1]'),('Assumed partial propellant','850 lb','Illustrative assumption'),('Normalized max acceleration ratio','1.42165','Derived reference ratio'),('Illustrative length scale','3.048 m','Derived from width')]
y=550
c.setFillColor(pale);c.rect(42,y-32,528,25,fill=1,stroke=0)
for x,t in [(48,'Reference item'),(300,'Value'),(420,'Origin')]:txt(x,y-22,t,10,navy,'Helvetica-Bold')
for i,(a,b,z) in enumerate(rows):
 row=y-53-22*i
 for x,t in [(48,a),(300,b),(420,z)]:txt(x,row,t,10,ink)
 c.setStrokeColor(line);c.line(42,row-6,570,row-6)
h(310,'Synthetic landing site selection')
para(42,291,'Three possible landing locations are placed in the planar model. Each is assigned a generated safety flag and at least one is safe. The hazard-aware modes pick the nearest safe candidate. The fixed-center mode uses the same shaped policy but disregards those flags. The precise site distance, safety thresholds, disturbances and descent start conditions are model assumptions.',528,10.5,15)
# terrain example
for i,(x,ok,label) in enumerate([(117,False,'Hazard'),(306,False,'Hazard'),(495,True,'Safe target')]):
 c.setFillColor(HexColor('#f7e8e2') if not ok else pale);c.roundRect(x-65,146,130,56,7,fill=1,stroke=0)
 c.setFillColor(HexColor('#bd654b') if not ok else teal);c.rect(x-42,165,84,8,fill=1,stroke=0)
 c.setFont('Helvetica-Bold',10);c.setFillColor(ink);c.drawCentredString(x,183,label)
 c.setFont('Helvetica',9);c.drawCentredString(x,152,str([-2,0,2][i])+' model units')
para(42,132,'Example terrain classification, not sensor imagery. The simulation assumes perfect access to the generated safety labels; it does not implement NASA lidar or hazard-detection hardware.',528,10,14,muted)
foot(2);c.showPage()
top('Controller and validation','Matched scenarios, reward objectives and reproducibility')
h(650,'Model and optimization')
y=para(42,631,'The abstract planar model integrates translational and angular motion with a dimensionless thrust limit, drag, wind and fixed mass within an episode. The cascaded PID-family baseline is selected from a 108-point development grid. Cross-entropy method (CEM) reward-driven search samples gains and updates the distribution toward high-return policies; it is not PPO or a neural-network controller.',528,10.5,15)
h(y-25,'Reward shaping vs naive reward')
y=para(42,y-43,'The shaped reward combines progress toward a safe target, time and fuel-proxy penalties and terminal outcome terms. The naive objective pays a per-step bonus for slow upright flight, which can encourage hovering. Both searches use the same initial gains and seed; each has 28 iterations, 48 candidate policies and 24 training cases per iteration. The final test uses a separate seed and 400 paired cases per controller.',528,10.5,15)
h(y-26,'Best development return')
img(R/'training_curves.png',42,195,528,195)
para(42,188,'The two return curves correspond to different objectives; absolute reward values are not directly comparable.',528,9,12,muted)
h(145,'Reproducible result')
para(42,127,'The package contains source code, trained gain parameters, 1,600 held-out observations, replay traces, figures, an offline dashboard and six automated Python tests. The separate Excel workbook recalculates one trajectory with editable initial conditions, terrain flags and model gains.',528,10.5,15)
foot(3);c.showPage()
top('Hazard avoidance and limitations','Ablation and model boundaries')
img(R/'combined_trajectory.png',42,449,528,219)
para(42,437,'This independent combined-disturbance example has an unsafe center. The shaped policy lands on the safe site; the fixed-center ablation contacts a hazardous site. Across 126 center-blocked cases, hazard-aware shaped RL succeeded 122 times and fixed-center RL succeeded zero times.',528,10.5,15)
# compact actual table
c.setFillColor(pale);c.rect(42,354,528,21,fill=1,stroke=0)
col=[48,235,317,396,480]
for x,t in zip(col,['Controller','Success','Failure','Timeout','Unsafe contact']):txt(x,361,t,9,navy,'Helvetica-Bold')
for j,(k,v) in enumerate(D['metrics'].items()):
 m=v['all'];yy=340-19*j
 for x,t in zip(col,[['Tuned PID','Shaped RL','Naive RL','Fixed target RL'][j],f"{100*m['success_rate']:.2f}%",f"{100*m['crash_rate']:.2f}%",f"{100*m['timeout_rate']:.2f}%",f"{100*m['unsafe_contact_rate']:.2f}%"]):txt(x,yy,t,9,ink)
 c.setStrokeColor(line);c.line(42,yy-5,570,yy-5)
h(253,'Limits and further work')
para(42,236,'The simulation is not a high-fidelity Morpheus model. It omits 6-DOF motion, propellant slosh, actual throttle and actuator behavior, aerodynamic variability, sensor noise, terrain imaging and contact dynamics. Fuel is a normalized proxy. One search per reward cannot establish broad statistical generalization; repeat across multiple seeds and add noisy terrain observations.',528,10,14)
h(161,'NASA sources')
refs=[('[1] Morpheus 1.5 VTB, slide 37','https://ntrs.nasa.gov/api/citations/20140001486/downloads/20140001486.pdf#page=37'),('[2] Morpheus VTB/ALHAT, TechPort 10686','https://techport.nasa.gov/projects/10686'),('[3] Morpheus/ALHAT flight-test summary','https://www.nasa.gov/technology/morpheus-team-completes-alhat-system-tests-on-prototype-lander/'),('[4] Morpheus flight control system analysis, NTRS 20140008284','https://ntrs.nasa.gov/citations/20140008284')]
for i,(label,url) in enumerate(refs):
 yy=144-19*i;txt(42,yy,label,9,teal);c.linkURL(url,(42,yy-3,565,yy+10),relative=0)
para(42,63,'Reference links are clickable. NASA provided no affiliation, endorsement, flight code or telemetry for this independent study.',528,8,10,muted)
foot(4);c.showPage();c.save()
