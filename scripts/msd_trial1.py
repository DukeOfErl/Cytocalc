#! /usr/bin/env python3
# Plots MSD vs time for a cytosim simulation of a bead
# Usage: ./script.py ../<datafolder>/* where datafolder contains TiralXX folders

import os
import sys
import glob
import matplotlib.pyplot as plt
import numpy as np
from multiprocessing import Process, Manager
import pandas as pd

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser
from csmparser import CYMParser
from csmsimulation import CSMSimulation

dirs = sys.argv[1:] # read foldernames

################# Analysis ####################

msd_vs_time_trials = Manager().list() # shared list

def get_msd(list, dir):
    traj_files = glob.glob(dir+'/*.txt')
    config_file = dir+'/configuration.cym'
    sim = CSMSimulation()
    # process the frames
    parser = CSMParser()
    for file in traj_files:
        sim.add_frame(parser.parse_frameFile(filename=file))
    list.append(sim.compute_time_avg_msd(log_log=False))

if __name__ == '__main__':
    job = [Process(target=get_msd , args=(msd_vs_time_trials, dir))
           for dir in dirs]
    _ = [p.start() for p in job]
    _ = [p.join() for p in job]

df = pd.DataFrame([x for x in msd_vs_time_trials])
msd_ensemble_avg = df.mean()
# print(msd_ensemble_avg)

msd_ensemble_avg.plot(loglog=False, legend=False)
# plt.axline((0,0),slope=1)
# plt.plot([0.1,1],[0.001,0.01])
plt.xlabel('Time difference')
plt.ylabel('MSD')
# plt.show()
# plt.savefig('plot.png')
