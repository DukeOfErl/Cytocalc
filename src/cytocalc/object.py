#! /usr/bin/env python3
"""
    Contains classes for objects and object groups
"""

class ObjectGroup():
    """ 
    A class for a an 'ObjectGroup'. An ObjectGroup is declared using

    .. code-block::

        set <object> <ObjectGroup>
    """
    def __init__(self,
                 name : str,
                 obj : str,
                 params_dict : dict
                 ):
        self.name = name
        self.params = params_dict
        self.obj = obj

    def __repr__(self):
        return "ObjectGroup()"

    def __str__(self):
        return self.name

    def get_param(self,parameter : str):
        return self.params[parameter]

crosslinker = ObjectGroup('crosslinker','couple',{})
print(crosslinker)
