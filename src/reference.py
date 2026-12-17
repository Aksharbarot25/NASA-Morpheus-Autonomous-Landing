"""Published vehicle reference and explicitly assumed toy-model scaling."""
from math import sqrt
NASA_HEIGHT_FT=9.0
NASA_WIDTH_FT=10.0
NASA_DRY_WEIGHT_LB=2245.0
NASA_70S_PROP_LB=1700.0
NASA_HD4_THRUST_LBF=4400.0
# Illustration only: half of the archived 70-s propellant allocation, not telemetry.
ASSUMED_REF_PROP_LB=NASA_70S_PROP_LB*.5
REF_WEIGHT_LB=NASA_DRY_WEIGHT_LB+ASSUMED_REF_PROP_LB
THRUST_RATIO=NASA_HD4_THRUST_LBF/REF_WEIGHT_LB
LENGTH_M=NASA_WIDTH_FT*.3048
TIME_S=sqrt(LENGTH_M/9.80665)
VELOCITY_MS=LENGTH_M/TIME_S
SOURCES=[
("NASA Morpheus 1.5 Vertical Testbed, slide 37 (archived configuration)",
 "https://ntrs.nasa.gov/api/citations/20140001486/downloads/20140001486.pdf#page=37"),
("NASA Morpheus VTB/ALHAT, TechPort project 10686",
 "https://techport.nasa.gov/projects/10686"),
("NASA Morpheus/ALHAT prototype flight-test summary",
 "https://www.nasa.gov/technology/morpheus-team-completes-alhat-system-tests-on-prototype-lander/"),
("Design and Analysis of Morpheus Lander Flight Control System, NTRS 20140008284",
 "https://ntrs.nasa.gov/citations/20140008284")]
