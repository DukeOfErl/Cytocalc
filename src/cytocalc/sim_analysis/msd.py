import freud
from cytocalc.sim_analysis.base import SimAnalyzerBase
from typing import List


class SimAnalyzerMSD(SimAnalyzerBase):
    """
    Class for analyzing Mean Squared Displacement (MSD) from simulation data.
    """

    def msd(self,
            start_frame: int = 0,
            end_frame: int = -1,
            box_size: List[float] = [],
            mode="window"):
        """
        Compute the Mean Squared Displacement (MSD) for particles in the simulation. Wrapper around
        freud's MSD package

        :param start_frame: int, frame number for starting MSD calculation, defaults to the first frame
        :param end_frame: int, frame at which MSD calculation ends, defaults to the last (-1) frame
        :param box_size: List[float], dimensions of box (assumes periodicty), ignore if non-periodic
        :param mode: str, 'window' or 'direct'. 'window' computes a time-window averaged MSD, using freud
        :return: dict, with time difference as key and corresponding MSD as value
        """

        init_frame = self.sim.frames[start_frame]

        sim_array = self.sim.get_np_object(start_frame, end_frame)

        # freud isn't thread_safe, breaks if we multithread elsewhere
        # so we disable multithreading in freud
        freud.parallel.NumThreads(1)

        msd_vs_DeltaT = {}

        if not box_size:
            # no box size specified, assume non-periodic
            t_avg_msd = freud.msd.MSD(mode=mode).compute(sim_array).msd
        else:
            box = freud.Box.from_box(
                box_size, dimensions=3
            )  # our position data is always in 3D
            t_avg_msd = freud.msd.MSD(box, mode=mode).compute(sim_array).msd

        # return timestamps along with MSD
        for count, frame in enumerate(self.sim.frames[start_frame:end_frame]):
            time = (
                frame.time - init_frame.time
            )  # time diff between start and curr frame
            msd_vs_DeltaT[time] = t_avg_msd[count]

        return msd_vs_DeltaT
