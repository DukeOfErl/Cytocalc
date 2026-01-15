import warnings
from scipy.stats import linregress
from cytocalc.sim_analysis.base import SimAnalyzerBase
from cytocalc.frame_analysis.network import FrameAnalyzerNetwork

class SimAnalyzerNetwork(SimAnalyzerBase):
    """
    Functions analyzing the network property of simulations
    """
    def contraction_rate(self,
                         start_frame = None,
                         end_frame   = None,
                         r_sq=0.9):
        """
        Obtain the contraction rate (rate of decrease in radius of network)
        between start_frame and end_frame
        """
        time = []
        radius = []
        for frame in self.sim.frames[start_frame:end_frame]:
            time.append(frame.time)
            radius.append(FrameAnalyzerNetwork(frame).radius())
        fit = linregress(time, radius)
        # warn if R^2 value is low
        if (fit.rvalue) ** 2 <= r_sq:
            warnings.warn("R-square value is too low!")
        return fit.slope
