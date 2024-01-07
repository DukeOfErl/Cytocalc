#! /usr/bin/env python3
# computes the radius of cytoskeletal network for a set of files
# and plot R vs time
# Run `../src/task_one ../data/<folder>/*.txt` in plots/ directory
# Ex: ../src/task_one.py data/2022_01_11_16_03_50/*.txt

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser

files = sys.argv[1:] # read filenames
r_vs_t = {}
# parse and extract radius vs time
for file in files:
    data = CSMParser.parsetxt(file)
    motors = int(data.csm.motor_count)
    r_vs_t[data.csm.time] = data.csm.compute_radius()

plt.plot(pd.DataFrame(r_vs_t.values(), index=r_vs_t.keys()), '--o')
plt.xlabel('Time (s)')
plt.ylabel(r'Radius ($\mu$m)')
plt.title(f'Network Size ({motors} motors)')

plt.savefig('task1_size_vs_time.png')

