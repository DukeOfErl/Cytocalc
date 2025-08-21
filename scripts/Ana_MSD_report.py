#! /usr/bin/env python3
# Usage: ./script.py <data-filename>

import os
import sys
import matplotlib.pyplot as plt
from cytocalc.csmparser import CSMParser

filename = "/scratch/ypollac1/Dropbox/MPIDS - git projects/2024Cytocalc/test/testfiles/reportFiles/bead1.txt"
parser = CSMParser()
sim = parser.parse_simFile(filename)

msd = sim.compute_time_avg_msd()
plt.plot(msd.keys(),msd.values())
plt.show()
