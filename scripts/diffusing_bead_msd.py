#! /usr/bin/env python3
# Usage: ./script.py <directory-containing-report####.txt-files>

import glob
import sys

import matplotlib.pyplot as plt

from cytocalc.csmparser import CSMParser
from cytocalc.csmsimulation import CSMSimulation

dir = sys.argv[1]  # read directory containing report files

frameFiles = glob.glob(dir + "/report*.txt")  # get all report files
parser = CSMParser()  # initialize the parser
sim = CSMSimulation()  # initialize a CSMSimulation

for file in frameFiles:
    sim.add_frame(parser.parse_frameFile(file))

msd = sim.compute_msd()
plt.plot(msd.keys(), msd.values(), "--o", c="black", lw=1)
plt.xlabel("Time difference (s)")
plt.ylabel(r"MSD ($\mu$m$^2$)")
plt.title("Mean Squared Displacement (diffusion)")
plt.tight_layout()
plt.savefig("MSD.png")
