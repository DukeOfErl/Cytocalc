#! /usr/bin/env python3

import pandas as pd
import numpy as np

@pd.api.extensions.register_dataframe_accessor("csm")
class CytoFrame:
    """
    Extends pandas dataframe (csm namespace)
    to hold information of cytosim frames

    These attributes and methods can be accessed
    thus: myData.csm.motor_count or myData.csm.fn()

    Attributes
    ----------
    motor_count : int
        number of motors    
    time : double
        time after simulation start

    Methods
    -------
    compute_com():
        returns the centre of mass of the filaments
    compute_radius():
        computes the radius of the filament network
    """
    def __init__(self, pandas_obj, **kwargs):
        self._validate(pandas_obj)
        self._obj = pandas_obj
        self.motor_count = None
        self.time = None

    @staticmethod
    def _validate(obj):
        # verify that the dataframe looks like a cytosim frame
        if not isinstance(obj.index, pd.MultiIndex):
            raise AttributeError("Data must have two indices")
        if len(obj.columns) != 3:
            raise AttributeError("Data must have three columns")

    def compute_com(self):
        """ returns centre of mass of filaments (uniform mass) """
        return np.array([self._obj[0].mean(), self._obj[1].mean()])

    def compute_radius(self):
        """ returns a measure of radius of filaments """
        # get position vectors of all points
        radial_vectors = self._obj.iloc[:,0:2] - self.compute_com()
        radial_dist = np.linalg.norm(radial_vectors, axis=1)
        radius = np.sqrt(2*np.mean(radial_dist**2))
        return radius
