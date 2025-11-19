#! /usr/bin/env python3

import matplotlib.pyplot as plt

from cytocalc.plotting import preparePlots, savefig

preparePlots()
fig = plt.figure(constrained_layout=True)
plt.plot([0, 1, 2], [1, 2, 3])
plt.xlabel("X-axis")
plt.ylabel("Y-axis")
savefig("Metadata.pdf")
