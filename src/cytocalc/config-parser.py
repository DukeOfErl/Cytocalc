#! /usr/bin/env python3

class ConfigParser():
    """
    A python parser for reading and extracting
    data from cytosim config files.
    """
    def __init__(self):
        action_list = ['set','new','run','change']
        sim_run = 0 # let users know if think change after sim has started

