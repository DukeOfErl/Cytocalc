import numpy as np
from cytocalc.frame_analysis.base import FrameAnalyzerBase


class FrameAnalyzerNetwork(FrameAnalyzerBase):
    """
    Functions analyzing the network property of frames
    """
    def center_of_mass(self):
        """returns centre of mass of all filaments together (uniform mass)"""
        if self.frame._npobj is None or len(self.frame._npobj) == 0:
            raise ValueError(
                "Cannot compute center of mass: no position data available"
            )
        return np.mean(self.frame._npobj, axis=0)


    def radius(self):
        """returns a measure of "network radius" of filaments (see appendix of Belmonte et al. Mol Syst Biol. 2017 Sep 27;13(9):941. doi: 10.15252/msb.20177796 in https://pmc.ncbi.nlm.nih.gov/articles/instance/5615920/bin/MSB-13-941-s001.pdf)"""
        if self.frame._npobj is None or len(self.frame._npobj) == 0:
            raise ValueError("Cannot compute radius: no position data available")
        # get position vectors of all points
        radial_vectors = self.frame._npobj - self.center_of_mass()
        radial_dist = np.linalg.norm(radial_vectors, axis=1)
        radius = np.sqrt(2 * np.mean(radial_dist**2))
        return radius
