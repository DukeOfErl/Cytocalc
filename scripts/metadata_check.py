#! /usr/bin/env python3

from cytocalc.plotting import savefig
from cytocalc.plotting import preparePlots
import matplotlib.pyplot as plt

preparePlots()
fig = plt.figure(constrained_layout=True)
plt.plot([0,1,2],[1,2,3])
plt.xlabel("X-axis")
plt.ylabel("Y-axis")
savefig("Metadata.png")
