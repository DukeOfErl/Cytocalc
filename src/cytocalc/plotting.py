import matplotlib
import seaborn as sns
from cytocalc import __version__

def preparePlots():
    sns.set_theme()
    sns.set_style("whitegrid", {'axes.edgecolor': "0"})
    sns.set_context("notebook", font_scale=1.5, rc={"lines.linewidth": 1.5})
    matplotlib.rcParams['mathtext.fontset'] = 'dejavusans'
    matplotlib.rcParams['figure.dpi'] = 100

def savefig(*args, **kwargs):
    matplotlib.pyplot.savefig(*args, metadata={'Software': f'Cytocalc {__version__}', **kwargs})
