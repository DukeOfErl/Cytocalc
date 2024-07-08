#! /usr/bin/env python3
# computes the radius of cytoskeletal network for a set of files
# and plot R vs time
# Run `../src/task_one ../data/<folder>/ in plots/ directory
# Ex: ../src/task_one.py data/2022_01_11_16_03_50

import os
import sys
import glob
import matplotlib.pyplot as plt
from multiprocessing import Process, Manager

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser
from csmparser import CYMParser

dir = sys.argv[1] # read foldername
motors = None

traj_files = glob.glob(dir+'/*.txt') # get the trajectory files
config_file = dir+'/configuration.cym'

# get the number of motors
simulation_params = CYMParser.parse_config(config_file)
motors = int(simulation_params['motor_count'])

# create a shared memory dict
r_vs_t = Manager().dict()

# parse and extract radius vs time
def get_frame_radius(dictionary,file):
    data = CSMParser.parsetxt(file)
    print(data.shape)
    # dictionary[data.csm.time] = data.csm.compute_radius()

# # spawn processes for each file, multithreaded analysis
# # if __name__ == '__main__':
# #     job = [Process(target=get_frame_radius, args=(r_vs_t, file)) for file in traj_files]
# #     _ = [p.start() for p in job]
# #     _ = [p.join() for p in job]

for file in traj_files:
    get_frame_radius(r_vs_t, file)
# sort the dict
r_vs_t = dict(sorted(r_vs_t.items()))

# plt.plot(r_vs_t.keys(), r_vs_t.values(), '--o', color='black', linewidth=1)
# plt.xlabel('Time (s)')
# plt.ylabel(r'Radius ($\mu$m)')
# plt.title(f'Network Size ({motors} motors)')

# plt.savefig(f't1_r-t_{motors}.png')
