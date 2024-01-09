#! /usr/bin/env python3
# Usage: ./script.py ../data/*

import os
import sys
import glob
import matplotlib.pyplot as plt
from multiprocessing import Process, Manager

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser
from csmparser import CYMParser
from csmsimulation import CSMSimulation

FRAMES = 4 # number of frames to use for contraction rate calculation

dirs = sys.argv[1:] # dirs containing simulations
cr_vs_motors = Manager().dict() # shared dictionary

def get_cont_rate(dictionary, dir):
    traj_files = glob.glob(dir+'/*.txt')
    config_file = dir+'/configuration.cym'
    sim = CSMSimulation()
    sim.params = CYMParser.parse_config(config_file)
    motors = int(sim.params['motor_count'])

    # process the frames
    for file in traj_files:
        sim.add_frame(CSMParser.parsetxt(file))
    dictionary[motors] = sim.contraction_rate(0,FRAMES) # add to dict

# spawn a process for each directory
if __name__ == '__main__':
    job = [Process(target=get_cont_rate, args=(cr_vs_motors, dir))
           for dir in dirs]
    _ = [p.start() for p in job]
    _ = [p.join() for p in job]

# sort the dict
cr_vs_motors = dict(sorted(cr_vs_motors.items()))

plt.plot(cr_vs_motors.keys(), cr_vs_motors.values(), '--o')
plt.xlabel('Number of Motors')
plt.ylabel(r'Contraction Rate ($\mu$ms$^{-1}$)')
plt.title('Contraction Rate vs Number of Motors')

plt.savefig('t2_cont-motors.png')
