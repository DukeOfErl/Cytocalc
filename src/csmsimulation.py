#! /usr/bin/env python3
# A CSMSimulation is a collection of CSMFrames and the
# simulation parameters (read from configurations.cym)

import csmframe
import warnings
import numpy as np
import pandas as pd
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

    def compute_msd(self, start_frame=0, end_frame=None, log_log=False):
        if end_frame is None:
            end_frame = len(self.frames)
        init_frame = self.frames[start_frame]
        init_disp = init_frame.csm._npobj

        msd_vs_time = {}
        for frame in self.frames[start_frame+1:end_frame]:
            time = round(frame.csm.time - init_frame.csm.time,4) # time diff between start and curr frame
            disp = frame.csm._npobj - init_disp
            msd = np.mean(np.sum(disp**2, axis=1))
            if log_log:
                msd_vs_time[np.log10(time)] = np.log10(msd)
            else:
                msd_vs_time[time] = msd
        return msd_vs_time

    def compute_time_avg_msd(self, start_frame=0, end_frame=None, log_log=False, compute_every=1):
        """
        Computes a 'time averaged MSD' i.e using all distinct displacements to extract more data.
        See [1] for futher details

        [1] https://en.wikipedia.org/wiki/Mean_squared_displacement#Definition_of_MSD_for_time_lags
        """
        if end_frame is None:
            end_frame = len(self.frames)

        def _average_keys(list_of_MSDs):
            """ Averages the value of each key

            Eg: input: [{1:10, 2:15, 3:20},{1:20, 2:5},{1:3}]
            output: [{1:11, 2:10, 3:20}]
            """
            df = pd.DataFrame([x for x in list_of_MSDs])
            return df.mean()

        msd_runs = [] # contains msd_vs_time dicts with different starting time
        for i in list(range(start_frame,end_frame,compute_every)):
            msd_runs.append(self.compute_msd(i,end_frame,log_log))
        msd_vs_DeltaT = _average_keys(msd_runs)
        return msd_vs_DeltaT
