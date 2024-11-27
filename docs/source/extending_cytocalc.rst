Extending Cytocalc
===================

Often, functions not present in Cytocalc would be required for analyzing
data. This section describes some of the implementation details in Cytocalc
and provides a few guidelines for creating new functionality.


Implementation Details
----------------------

#. Cytocalc provides :class:`.CSMSimulation` and :class:`.CSMFrame` objects.
#. Check if the function is meaningful for a frame or the entire simulation:

   - Radius of the Network (:meth:`.compute_radius`) is a method of :class:`.CSMFrame`.
   - Rate of Contraction (:meth:`.contraction_rate`) is a method of :class:`.CSMSimulation`.
#. Functions like :func:`.theoretical_cont_rate` which do not directly use Cytosim data 
   can be placed in ``helper.py``.
#. The data in a :class:`.CSMFrame` is accessible as either a Pandas dataframe(``pandas_obj``) or a Numpy array (``np_obj``).
#. A :class:`.CSMSimulation` contains a list of :class:`.CSMFrame` objects, which can be accessed
   using the ``frames`` attribute.

Coding Guidelines
------------------

#. Cytocalc uses `Sphinx <www.sphinx-doc.org>`_ to automatically generate code documentation.
   Hence, we strongly suggest using `docstrings <https://www.sphinx-doc.org/en/master/usage/extensions/napoleon.html#google-vs-numpy>`_.
