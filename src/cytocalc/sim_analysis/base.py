class SimAnalyzerBase:
    """
    Base class for analyzing simulation data.
    """
    def __init__(self, sim: 'CSMSimulation'):
        self.sim = sim

