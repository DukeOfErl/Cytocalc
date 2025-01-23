#! /usr/bin/env python3

import sys
import argparse
import ast
from cytocalc.csmparser import CSMParser
import os
import matplotlib.pyplot as plt


# if len(sys.argv) != 2:
# 	print("Usage: python script.py report_name '[Lx, Ly, Lz]'")
# 	sys.exit(1)

# data_filename = sys.argv[1]
# # Convert the string representation of the list to an actual list
# box_size = ast.literal_eval(sys.argv[2])


input_parser = argparse.ArgumentParser(description='Process a report filename and a box size from the command line.')
input_parser.add_argument('filename', type=str, help='The filename to process')
input_parser.add_argument('box_size', type=str, help='Box size in form of a list of float values')

args = input_parser.parse_args()

try:
    box_size = ast.literal_eval(args.box_size)
    if not isinstance(box_size, list) or not all(isinstance(item, float) for item in box_size):
        raise ValueError
except (ValueError, SyntaxError):
    print('Error: The second argument must be the box size. Example: "[1.0, 2.0, 3.0]"')
    sys.exit(1)

data_filename = args.filename

# Example usage of the parsed arguments
print(f'Filename: {data_filename}')
print(f'Box size: {box_size}')

# data_filename =  "./data/crosslinked_network/fiber_point.txt"
# data_filename =  "./data/crosslinked_network/couple_state.txt"
# data_filename =  "./data/crosslinked_network/bead.txt"
# box_size = [2.8, 2.8, 2.8]

r_max = None
if (r_max is not None) and (r_max > min(box_size) * 0.5 * 0.9999):
	raise ValueError(f"r_max ({r_max}) is bigger than min(box_size) * 0.5 * 0.9999 ({min(box_size) * 0.5 * 0.9999}). Freud requires r_max to be less than half the box size of the minimal dimension.")

input_parser = CSMParser()
sim = input_parser.parse_simFile(data_filename)

rdf, bin_centers = sim.compute_rdf(box_size, r_max = r_max,end_frame = -1)
plt.plot(bin_centers, rdf, label='RDF')
plt.xlabel('Distance')
plt.ylabel('RDF')
plt.title('Radial Distribution Function')
plt.show()
plt.savefig('RDF.png')
