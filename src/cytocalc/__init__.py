from importlib.metadata import version

try:
    from ._version import __version__
except ImportError:
    __version__ = version("cytocalc")
