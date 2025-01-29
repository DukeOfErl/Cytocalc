# Cytocalc: An Open-Source Analysis Tool for Cytosim Simulations of the Cytoskeleton
## Göttingen Univeristy, Renewing Active Matter group, 2024

Cytocalc is an open-source code suite for parsing and analyzing outputs from the Cytosim© simulation package (itself developed by François Nédélec, see cytosim.org).
Cytocalc can be used for both biological oriented and soft-matter physics oriented research questions. Initial analysis functionality is offered, such as  for the measurement of an actomyosin contraction rate and of viscoelasticity via the complex shear modulus.

In addition to analysis functions implemented fully by the Cytocalc deveoplers, Cytocalc also offers some functions from the Freud package (https://github.com/glotzerlab/freud) or functions that call on Freud to then produce higher level functionality.

Operating systems: The code has been written (and tested to work) on Fedora 39. The following steps in setting up the code should work in most UNIX-based systems. It should also be easy to port this to Windows, but the code has not been tested there.

### Getting Started

The [Cytocalc documentation](https://vadakkeputha.pages.gwdg.de/csmparser) provides detailed instructions on installing and using Cytocalc.

#### Clone the repository
```
git clone <link>
```
#### Install the package
```
pip install -e .
```
#### Run an example script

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

An example of a simple script is discussed below

### Writing Scripts

In this section, we write a simple script that calculates the contraction rate of an actomyosin network for which data is stored in
a given simulation folder. The entire script can also be found in the `scripts` directory.

To import the code from `src`, it must be installed as a module (as demonstrated above). Alternatively, we
can also add it to the SYSPATH, as shown below:

```
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
```

We import the glob module for retrieving the `.txt` files in a directory. From the 
`src` folder, we import the CSMParser and the CSMSimulation classes.

```
import glob
from csmparser import CSMParser
from csmsimulation import CSMSimulation
```

Read the first argument provided together with the python script call - this would be a dir
containing a few `report####.txt` files, each corresponding to frames of the simulation.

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


To contact the developers email Yoav G. Pollack at yoavpol@gmail.com
We acknowledge support by the Deutsche Forschungsgemeinschaft (DFG, German Research Foundation) – Project-ID 449750155 – RTG 2756, project A3
