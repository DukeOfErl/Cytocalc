#! /usr/bin/env python3

import sys

import matplotlib.pyplot as plt

from cytocalc.csmparser import CSMParser

data_filename = sys.argv[1]
parser = CSMParser()
sim = parser.parse_simFile(data_filename)
bound_clinkrs = sim.bound_couple_vs_time()
plt.plot(bound_clinkrs.keys(), bound_clinkrs.values())
plt.xlabel("Time (s)")
plt.ylabel("Count")
plt.title("Number of Bound Crosslinkers")
plt.savefig("bound_crosslinker.png")
