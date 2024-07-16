#! /usr/bin/env python3
# Usage: ./script.py ../data/*

import os
import sys
import glob
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
from multiprocessing import Process, Manager

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser
from csmparser import CYMParser
from csmsimulation import CSMSimulation
from helper import theoretical_cont_rate as thr

FRAMES = 7 # number of frames to use for contraction rate calculation
BUCKLE = 3 # buckle threshold

dirs = sys.argv[1:] # dirs containing simulations

############ Analysis of Simulation Data ###########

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
    dictionary[motors] = sim.contraction_rate(0,FRAMES, 0.95) # add to dict

# spawn a process for each directory
if __name__ == '__main__':
    job = [Process(target=get_cont_rate, args=(cr_vs_motors, dir))
           for dir in dirs]
    _ = [p.start() for p in job]
    _ = [p.join() for p in job]

# sort the dict
cr_vs_motors = dict(sorted(cr_vs_motors.items()))

############ Theoretical Prediction ###############

config = dirs[0]+'/configuration.cym' # choose a config file
sim_params = CYMParser.parse_config(config)

def thr_optimize(m_count, scale):
    c_count = 50000 - 5*m_count # check paper for relation
    return thr(m_count,c_count,sim_params,BUCKLE,scale)

# find optimal scale factor
popt,_ = curve_fit(thr_optimize, list(cr_vs_motors.keys()), list(cr_vs_motors.values()))
scale = popt[0]
th_motors = np.linspace(0,10000,100) # theoretical number of motors
th_cont_rate = np.vectorize(thr_optimize, excluded=['scale'])(th_motors, scale)

############ Plotting ###################$

fig = plt.figure()    
ax1 = fig.add_subplot(111)    
ax2 = ax1.twiny()

ax1.plot(cr_vs_motors.keys(), cr_vs_motors.values(), '.', label='Simulations', color='black')
ax1.plot(th_motors, th_cont_rate, label='Theory', color='black', linewidth=1)

ax2Ticks = ax1.get_xticks()

def tick_function(X):
    return [50000 - 5*x for x in X]

ax2.set_xticks(ax2Ticks)
ax2.set_xbound(ax1.get_xbound())
ax2.set_xticklabels(tick_function(ax2Ticks))

ax1.set_xlabel('Number of Motors')
ax2.set_xlabel('Number of Crosslinkers')
ax1.set_ylabel(r'Contraction Rate ($\mu$ms$^{-1}$)')

ax1.legend()
plt.title('Contraction Rate vs Number of Motors')
plt.tight_layout(w_pad=3)
plt.savefig('t2_c_rate-motors.png')
