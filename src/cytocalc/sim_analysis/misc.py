from cytocalc.sim_analysis.base import SimAnalyzerBase

class SimAnalyzerMisc(SimAnalyzerBase):
    def bound_couple_vs_time(self, start_frame: int = 0, end_frame: int = -1):
        """
        Get the number of bound hands as a function of time

        :param start_frame: int, frame number for starting calculation, defaults to the first frame
        :param end_frame: int, frame at which calculation ends, defaults to the last (-1) frame
        :return: dict, with time as key and corresponding bound crosslinker count `s value
        """
        AA_vs_time = {}
        for frame in self.sim.frames[start_frame:end_frame]:
            AA_vs_time[frame.time] = int(frame.data["AA"].iloc[0])
        return AA_vs_time
