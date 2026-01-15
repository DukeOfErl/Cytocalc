#! /usr/bin/env python3
# A CSMSimulation is a collection of CSMFrames and the
# simulation parameters (read from configurations.cym)

import warnings
from bisect import insort
from typing import List

import numpy as np

from cytocalc.sim_analysis.msd import SimAnalyzerMSD
from cytocalc.sim_analysis.misc import SimAnalyzerMisc
from cytocalc.sim_analysis.network import SimAnalyzerNetwork


class CSMSimulation:
    """
    Contains a set of CSMFrames that form a simulation.
    Also contains the simulation parameters.
    """

    def __init__(self):
        self.frames = []  # list containing cytosim frames
        self.params = {}  # dict containing simulation

    def add_frame(self, csmframe):
        """Adds a CSMFrame to the simulation
        at the correct time (frame1.time < frame2.time)"""
        insort(self.frames, csmframe, key=lambda x: x.time)

    def get_np_object(self, start_frame="0", end_frame=None):
        """Constructs a numpy object from csm frame data
        of shape (n_frames,n_particles,3)"""
        np_frames = [frame._npobj for frame in self.frames[start_frame:end_frame]]
        return np.stack(np_frames)

    def contraction_rate(self, start_frame=None, end_frame=None, r_sq=0.9):
        """Obtain the contraction rate (rate of decrease in radius of network)
        between start_frame and end_frame"""
        warnings.warn("Deprecated. Use SimAnalyzerNetwork(sim).contraction_rate() instead", DeprecationWarning)
        return SimAnalyzerNetwork(self).contraction_rate(start_frame, end_frame, r_sq)

    def compute_msd(self, start_frame: int = 0, end_frame: int = -1, box_size: List[float] = []):
        """
        Compute Mean Squared Displacement (direct) of objects.

        :param start_frame: int, frame number for starting MSD calculation, defaults to the first frame
        :param end_frame: int, frame at which MSD calculation ends, defaults to the last (-1) frame
        :return: dict, with time difference as key and corresponding MSD as value
        """
        warnings.warn("Deprecated. Use SimAnalyzerMSD(sim).msd() instead", DeprecationWarning)
        return SimAnalyzerMSD(self).msd(start_frame = start_frame,
                                        end_frame   = end_frame,
                                        box_size    = box_size,
                                        mode        = 'direct')

    def compute_time_avg_msd(
        self, start_frame: int = 0, end_frame: int = -1, box_size: List[float] = []
    ):
        """
        Computes a 'time averaged MSD' i.e using all distinct displacements to extract more data.
        See [1] for futher details

        [1] https://en.wikipedia.org/wiki/Mean_squared_displacement#Definition_of_MSD_for_time_lags

        :param start_frame: int, frame number for starting MSD calculation, defaults to the first frame
        :param end_frame: int, frame at which MSD calculation ends, defaults to the last (-1) frame
        :param box_size: List[float], dimensions of box (assumes periodicty), ignore if non-periodic
        :return: dict, with time difference as key and corresponding MSD as value
        """
        warnings.warn("Deprecated. Use SimAnalyzerMSD(sim).msd() instead", DeprecationWarning)
        return SimAnalyzerMSD(self).msd(start_frame = start_frame,
                                        end_frame   = end_frame,
                                        box_size    = box_size,
                                        mode        = 'window')

    def bound_couple_vs_time(self, start_frame: int = 0, end_frame: int = -1):
        """
        Get the number of bound hands as a function of time

        :param start_frame: int, frame number for starting calculation, defaults to the first frame
        :param end_frame: int, frame at which calculation ends, defaults to the last (-1) frame
        :return: dict, with time as key and corresponding bound crosslinker count `s value
        """
        warnings.warn("Deprecated. Use SimAnalyzerMisc(sim).bound_couple_vs_time() instead", DeprecationWarning)
        return SimAnalyzerMisc(self).bound_couple_vs_time(start_frame, end_frame)
