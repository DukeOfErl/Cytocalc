#! /usr/bin/env python3
# Usage: ./script.py <data-filename>

import os
import sys

import matplotlib.pyplot as plt

sys.path.append(os.path.join(os.path.dirname(__file__), "../src"))
from cytocalc.csmparser import CSMParser

filename = sys.argv[1]
parser = CSMParser()
sim = parser.parse_simFile(filename)

print(len(sim.frames))
print(sim.get_np_object().shape)
