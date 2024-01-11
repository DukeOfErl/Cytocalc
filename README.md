# Technical Interview - Göttingen 2024

This repository contains the code (and plots) generated as a part of the Technical
Interview for a Visiting Master's project at the University of Göttingen. The code
has been written (and tested to work) on Fedora 39. The following steps in setting
up the code should work in most UNIX-based systems. It should also be easy to port
this to Windows, but the code has not been tested there.

### Getting Started

Clone the repository. The git repository does not store the data files, which will
have to be downloaded separately and stored in `<git repo root>/data/`

```
git clone <link>
cd exercise_jan2023/
mkdir data
tar -xvf <data-tar-file> ./data/
```

To run the task scripts and generate plots in the `plots` directory,

```
cd plots
rm *.png
../scriptlets/task_one.py ../data/<some-folder>/
../scriptlets/task_two.py ../data/
```

The task scripts use the core functions defined in files in `src`. The recommended
way of using the code is to make scripts which call the functions and then produce
plots etc. Functions that are re-usable and can be applied broadly must be present
in the `src` directory.

An example of a simple script has been discussed below

### Writing Scripts

In this section, we write a simple script that calculates the contraction rate for
a given simulation folder. The script is written in the `scriptlets` directory.

To import the code from `src`, it must be installed as a module. Alternatively, we
can also add it to the SYSPATH, as shown below:

```
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
```

We import the glob module for selecting the `.txt` files in a directory. From the 
`src` folder, we import the CSMParser and the CSMSimulation classes.

```
import glob
from csmparser import CSMParser
from csmsimulation import CSMSimulation
```

Read the first argument of when the python script is called - this would be a dir
containing a few `report####.txt` corresponding to frames of a simulation.

```
dir = sys.argv[1]
```

Find the `.txt` files in this directory.

```
frame_files = glob.glob(dir+'*.txt')
```

Parse each frame and add it to a simulation.

```
sim = CSMSimulation()
for frame_file in frame_files:
    frame = CSMParser.parsetxt(frame_file)
    sim.add_frame(frame)
```

Print the contraction rate of the simulation.

```
print(sim.contraction_rate())
```

This will return the contraction rate in Cytosim units (μm/s).

```
$ ./contrate.py ../data/2022_01_10_22_17_56/
-0.07988585749886662
```
