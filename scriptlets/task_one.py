#! /usr/bin/env python3
# computes the radius of cytoskeletal network for a set of files
# and plot R vs time
# Run `../src/task_one ../data/<folder>/*.txt` in plots/ directory
# Ex: ../src/task_one.py data/2022_01_11_16_03_50/*.txt

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
from multiprocessing import Process, Manager

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser

files = sys.argv[1:] # read filenames
motors = None

# create a shared memory dict
r_vs_t = Manager().dict()

# parse and extract radius vs time
def get_frame_radius(dictionary,file):
    data = CSMParser.parsetxt(file)
    dictionary[data.csm.time] = data.csm.compute_radius()

# spawn processes for each file, multithreaded analysis
if __name__ == '__main__':
    job = [Process(target=get_frame_radius, args=(r_vs_t, file)) for file in files]
    _ = [p.start() for p in job]
    _ = [p.join() for p in job]

# sort the dict
r_vs_t = dict(sorted(r_vs_t.items()))

plt.plot(pd.DataFrame(r_vs_t.values(), index=r_vs_t.keys()), '--o')
plt.xlabel('Time (s)')
plt.ylabel(r'Radius ($\mu$m)')
plt.title(f'Network Size ({motors} motors)')

plt.savefig(f't1_r-t_{motors}.png')
