#! /usr/bin/env python3

from cytocalc.csmparser import CSMParser
from cytocalc.csmsimulation import CSMSimulation
import matplotlib.pyplot as plt
import pandas as pd
import os

run_dir = "run0001"
txt_path = os.path.join(run_dir, "end.txt")
parser = CSMParser()
sim = parser.parse_simFile(txt_path)

aster_data = sim.count_asters(dx_thresh=0.05, dy_thresh=0.05, end_type='plus')
times, counts = zip(*aster_data)

# Speichern
df = pd.DataFrame({'time': times, 'aster_count': counts})
df.to_csv(os.path.join(run_dir, "aster_count.csv"), index=False)

# Plot
plt.figure()
plt.plot(times, counts, marker='o')
plt.xlabel("Time")
plt.ylabel("Number of Asters")
plt.title("Aster count over time")
plt.tight_layout()
plt.savefig(os.path.join(run_dir, "aster_count.png"))
plt.close()