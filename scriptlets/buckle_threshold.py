#! /usr/bin/env python3
# Usage: ../scriplets/buckle_threshold.py ../data/<data_folder>/
# generates a graph with the theoretical prediction for
# two buckle threshold values - 10 and 4.5 (10 - paper, 4.5 - predicted)

import os
import sys
import glob
import numpy as np
import matplotlib.pyplot as plt
from multiprocessing import Process, Manager

# add the module to syspath - hack to enable modularity
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CYMParser
from helper import theoretical_cont_rate as thr

dir = sys.argv[1] # read foldername
config_file = dir+'/configuration.cym'
sim_params = CYMParser.parse_config(config_file)
motors = np.linspace(0,10000, 100)

min = -1 # scaling factor for each curve is different, use a min to rescale
# bake in all functions other than motor_count:
def thr_motors(m_count,buckle_thresh):
    c_count = 50000 - 5*m_count # number of crosslinkers
    return thr(m_count,c_count,sim_params,buckle_thresh,1)

get_cont_rate = np.vectorize(thr_motors, excluded=['buckle_thresh'])
# contraction rate for actual data (used in paper)
cont_rate_actual = -1*get_cont_rate(motors, 10)
cont_rate_actual = min/(cont_rate_actual.min())*cont_rate_actual # scale to -1
# contraction rate for new data (used in tasks)
cont_rate_new = -1*get_cont_rate(motors, 4.5)
cont_rate_new = min/(cont_rate_new.min())*cont_rate_new

plt.plot(motors,cont_rate_new, label = 'Buckle Threshold = 4.5', color='black', linewidth=1)
plt.plot(motors,cont_rate_actual, '-.', label = 'Buckle Threshold = 10', color='black', linewidth=1)
plt.ylabel('Contraction Rate (scaled)')
plt.xlabel('Number of Motors')
plt.title('Theoretical Contraction Rate vs Motor Count')
plt.legend()
plt.savefig('theoretical_cont_rate.png')
