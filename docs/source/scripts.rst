
Creating Scripts
=================

In this section, we explore ``Cytocalc`` by creating two simple scripts. The :doc:`code
reference</cytocalc>` lists all functions available for usage. Some example scripts can
be found in the ``scripts`` directory.

Before importing, make sure ``cytocalc`` has been :doc:`installed</installation>`.

.. code-block:: py

        import matplotlib.pyplot as plt
        from cytocalc.csmparser import CSMParser

Example 1: MSD of beads
-----------------------

**Simulation details:** A cytosim simulation is run with *N* beads in an actin network.
The report is then generated using ``report bead:position beads.txt``

We use the parser to read the report file and generate a cytosim simulation ``CSMSimulation``.

.. code-block:: py

        filename = '<path-to-beads.txt>'
        parser = CSMParser()
        sim = parser.parse_simFile(filename)

The ``parse_simFile`` function is used because ``report`` generates a single file containing data
from every frame.

We can now use the mean squared displacement (MSD) function to compute the MSD of the system.

.. code-block:: py

        msd = sim.compute_time_avg_msd()
        plt.plot(msd.keys(),msd.values())
        plt.show()

Example 2: Contraction rate of network
--------------------------------------

**Simulation details:** An actin-like network with motors and crosslinkers. The position
of fibres (i.e points on the fibre) is reported using ``reportf``, creating a directory
structure as follows

.. code-block:: sh

        .
        ├── config.cym
        ├── motor_count1000
        │   ├── report0001.txt
        │   ├── ...
        │   └── report0040.txt
        ├── motor_count2000
        │   ├── report0001.txt
        │   ├── ...
        │   └── report0040.txt
        ├── motor_count3000
        │   ├── report0001.txt
        │   ...
        ...

We import the glob module for selecting the ``.txt`` files in a directory. From the 
package, we also import the CSMSimulation class.

.. code-block:: py

        import glob
        from cytocalc.csmsimulation import CSMSimulation

Read the first argument of when the python script is called - this would be a dir
containing a few ``report####.txt`` corresponding to frames of a simulation.

.. code-block:: py

        dir = sys.argv[1]

Find the `.txt` files in this directory.

.. code-block:: py

        frame_files = glob.glob(dir+'*.txt')

Parse each frame and add it to a simulation.

.. code-block:: py

        sim = CSMSimulation()
        for frame_file in frame_files:
            frame = CSMParser.parse_frameFile(frame_file)
            sim.add_frame(frame)

Print the contraction rate of the simulation.

.. code-block:: py

        print(sim.contraction_rate())

This will return the contraction rate in Cytosim units (μm/s).

.. code-block:: sh

        $ ./contrate.py ../data/2022_01_10_22_17_56/
        -0.07988585749886662

This can be easily extended to plot the change in contraction rate as a function of motor count.
