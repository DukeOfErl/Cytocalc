#! /usr/bin/env python3
# A CSMSimulation is a collection of CSMFrames and the
# simulation parameters (read from configurations.cym)

import csmframe
from scipy.stats import linregress
from bisect import insort

class CSMSimulation:
    """
    Contains a set of CSMFrames that form a simulation.
    Also contains the simulation parameters.
    """

    def __init__(self):
        self.frames = [] # list containing cytosim frames
        self.parameters = {} # dict containing simulation

    def add_frame(self, csmframe):
        """ Adds a CSMFrame to the simulation
        at the correct time (frame1.time < frame2.time)"""
        insort(self.frames, csmframe, key=lambda x: x.time)

    def contraction_rate(self, start_frame=None, end_frame=None):
        time = []
        radius = []
        for frame in self.frames[start_frame:end_frame]:
            time.append(frame.time)
            radius.append(frame.compute_radius)
        fit = linregress(time, radius)
        return fit.slope
