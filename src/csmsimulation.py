#! /usr/bin/env python3
# A CSMSimulation is a collection of CSMFrames and the
# simulation parameters (read from configurations.cym)

import csmframe
import warnings
import numpy as np
from scipy.stats import linregress
from bisect import insort

class CSMSimulation:
    """
    Contains a set of CSMFrames that form a simulation.
    Also contains the simulation parameters.
    """

    def __init__(self):
        self.frames = [] # list containing cytosim frames
        self.params = {} # dict containing simulation

    def add_frame(self, csmframe):
        """ Adds a CSMFrame to the simulation
        at the correct time (frame1.time < frame2.time)"""
        insort(self.frames, csmframe, key=lambda x: x.csm.time)

    def contraction_rate(self, start_frame=None, end_frame=None, r_sq = 0.9):
        time = []
        radius = []
        for frame in self.frames[start_frame:end_frame]:
            time.append(frame.csm.time)
            radius.append(frame.csm.compute_radius())
        fit = linregress(time, radius)
        # warn if R^2 value is low
        if (fit.rvalue)**2 <= r_sq:
            warnings.warn('R-square value is too low!')
        return fit.slope

    def compute_msd(self, start_frame=0, end_frame=None, log_log=True):
        msd_vs_time = {}
        init_disp = self.frames[start_frame].csm._npobj
        for frame in self.frames[start_frame+1:end_frame]:
            time = frame.csm.time
            disp = frame.csm._npobj - init_disp
            msd = np.mean(np.sum(disp**2, axis=1))
            if log_log:
                msd_vs_time[np.log10(time)] = np.log10(msd)
            else:
                msd_vs_time[time] = msd
        return msd_vs_time
