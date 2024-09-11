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
        self._npobj = self._obj.to_numpy(dtype=float)
        self.time = None # time after simulation started

    @staticmethod
    def _validate(obj):
        # verify that the data looks like a cytosim frame
        if not isinstance(obj.index, pd.MultiIndex):
            raise AttributeError("Data must have two indices")
        # if len(obj.columns) != 3:
        #     raise AttributeError("Data must have three columns")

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

    def QuantDensity(self):
        """ returns the spatial distribution of density """
        # dimention of the data
        dim = self._npobj.shape[1]       
        # Define the spatial ranges over which density is measured
        Range = [np.linspace(np.min(self._npobj[:,i]),np.max(self._npobj[:,i]),20) for i in range(dim)]
        # Define the box size to measure density
        Delta = [(np.max(self._npobj[:,i])-np.min(self._npobj[:,i]))/20.0 for i in range(dim)]
        Density = np.zeros(20**dim)
        Position = np.zeros((20**dim),dim))
        i=0
        for x in Range[0]:
            xIndex = np.logical_and(Data[:,0]<x+Delta[0], Data[:,0]>x-Delta[0])
            if dim > 1 :
                for y in Range[1]:
                    yIndex = np.logical_and(Data[:,1]<y+Delta[1], Data[:,1]>y-Delta[1])
                    if dim > 2:
                        for z in Range[2]:
                            zIndex = np.logical_and(Data[:,2]<z+Delta[2], Data[:,2]>z-Delta[2])
                            # How many nodes are in this box
                            Density[i] = np.sum( np.logical_and(np.logical_and(xIndex, yIndex), zIndex))
                            Position[i,:] = np.array([x,y,z])
                            i += 1
                    else:
                        Density[i] = np.sum((np.logical_and(xIndex, yIndex))
                        Position[i,:] = np.array([x,y])
                        i += 1
            else:
                Density[i] = np.sum(xIndex)
                Position[i] = np.array([x])
                i += 1            

        return Position, Density/(np.prod(np.array(Delta)))                    