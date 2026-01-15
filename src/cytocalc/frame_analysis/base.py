class FrameAnalyzerBase:
    """
    Base class for analyzing frame data.
    """
    def __init__(self, frame: 'CSMFrame'):
        self.frame = frame

