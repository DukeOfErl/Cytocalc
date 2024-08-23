#! /usr/bin/env python3
# Usage: ./script.py <data-filename>

import os
import sys
import matplotlib.pyplot as plt

sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser

filename = sys.argv[1]
parser = CSMParser()
sim = parser.parse_simFile(filename)

msd = sim.compute_time_avg_msd()
plt.plot(msd.keys(),msd.values())
plt.show()
