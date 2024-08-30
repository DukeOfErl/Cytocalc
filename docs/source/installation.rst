
Installation
=============

.. note::
   The following instructions are for installing the project directly from the git repository. Once it is available on pypi.org, it can be installed as a regular package

#. Clone the git repository locally

   .. code-block:: sh

      $ git clone https://gitlab.gwdg.de/vadakkeputha/csmparser
      $ cd csmparser

#. Create a python virtual environment for installing the package

   .. code-block:: sh

      $ python -m venv .venv

#. Activate the virtual environment, and install the package

   .. code-block:: sh

      $ source .venv/bin/activate
      (.venv) $ pip install -r requirements.txt
      (.venv) $ pip install -e .
   
   Using the ``-e`` flag automatically updates the package if it has been edited.

#. ``Cytocalc`` has been installed! Now you can :doc:`use scripts</scripts>` (or :doc:`create them</creating_scripts>`) and analyze code using ``Cytocalc``
