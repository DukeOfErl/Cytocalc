#! /usr/bin/env python3

import numpy as np
import pandas as pd

@pd.api.extensions.register_dataframe_accessor("csm")
class CSMFrame:
    """
    Extends pandas dataframe (csm namespace)
    to hold information of cytosim frames

    These attributes and methods can be accessed
    thus: myData.csm.time or myData.csm.fn()
    """
    def __init__(self, pandas_obj, **kwargs):
        self._validate(pandas_obj)
        self._obj = pandas_obj
        self._npobj = self._get_pos_nparray()
        self.time = None # time after simulation started

    @staticmethod
    def _validate(obj):
        return

    def _get_pos_nparray(self):
        """
        obtains 3D position frome parsed
        data. If simulation is 2D or 1D
        other dimensions are set to 0
        """
        obj = self._obj
        if 'posX' not in obj.columns:
            return None
        if 'posY' not in obj.columns:
            obj['posY'] = 0
        if 'posZ' not in obj.columns:
            obj['posZ'] = 0
        return obj[['posX','posY','posZ']].to_numpy(dtype=float)

    def compute_com(self):
        """ returns centre of mass of filaments (uniform mass) """
        return np.mean(self._npobj, axis=0)
        # return np.array([pd.to_numeric(self._obj[0]).mean(), pd.to_numeric(self._obj[1]).mean()])

    def compute_radius(self):
        """ returns a measure of radius of filaments """
        # get position vectors of all points
        radial_vectors = self._npobj - self.compute_com()
        radial_dist = np.linalg.norm(radial_vectors, axis=1)
        radius = np.sqrt(2*np.mean(radial_dist**2))
        return radius
