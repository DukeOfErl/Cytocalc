#! /usr/bin/env python3
# Contains classes CSMParser (for parsing trajectory file: report####.txt)
# and CYMParser (for parsing simulation parameters: configurations.cym)

import os
import re
import warnings
import csmframe
import pandas as pd

class CSMParser:
    """
    Parses the cytosim trajectory file for a given frame
    Returns an extended DataFrame object (CSMFrame)
    """
    def parsetxt(file):
        """ Parses the cytosim trajectory file """
        data_dict = {} # dictionary to store the dataframe object
        filament_pos = 0 # point of the filament
        time = 0

        with open(file, 'r') as file_object:
            # define the regex patterns
            data_pattern = re.compile(r' + (?P<filament>\d+) +'
                                      r'(?P<xpos>\S+) +'
                                      r'(?P<ypos>\S+) +'
                                      r'(?P<curv>\S+)\n'
                                      )
            time_pattern = re.compile(r'% time (?P<time>\d+\.\d+)')

            for line in file_object:
                # extract data if match
                if match := data_pattern.match(line):
                    filament_pos += 1 # position on the filament
                    filament_no = match.group('filament')
                    xpos = match.group('xpos')
                    ypos = match.group('ypos')
                    curv = match.group('curv')
                    data_dict[(filament_no, filament_pos)] = [float(xpos),
                                                              float(ypos),
                                                              float(curv)]

                # parse comments
                elif line.startswith('%   fiber f'):
                    filament_pos = 0
                elif match := time_pattern.search(line): # obtain frame time
                    time = float(match.group('time'))

        # convert data_dict into a CSMFrame object
        mux = pd.MultiIndex.from_tuples(data_dict.keys())
        frame_data = pd.DataFrame(list(data_dict.values()), index=mux)

        # append csmframe attributes
        frame_data.csm.time = time
        return frame_data


class CYMParser:
    """
    A Class for parsin the configuration file (configuration.cym)
    Returns a dictionary that can be used in a CSMSimulation
    """
    def parse_config(config_file):
        """ Parses configuration file using regex to get params """
        param_dictionary = {}
        # construct regex dictionaries
        # parameters in rx_dict are automatically added to the simulation parameters
        rx_dict = {
                'motor_count':re.compile(r'new (?P<motor_count>\d+) couple motor'),
                'cell_radius':re.compile(r' +geometry = circle (?P<cell_radius>\d+)'),
                'crosslinker_count':re.compile(r'new (?P<crosslinker_count>\d+) couple crosslinker'),
                'filament_count': re.compile(r'new (?P<filament_count>\d+) fiber filament')
                }

        # object_dict is used to obtain parameters that belong to an object, like motors
        object_dict = {
                'plus_motor':re.compile(r'set hand plus_motor'),
                'binder':re.compile(r'set hand binder'),
                'filament' : re.compile(r'(set fiber filament|new \d+ fiber filament)')
                }

        # the object attributes end here
        end_pattern = re.compile(r'}')
        attribute_pattern = re.compile(r' +(?P<attr_name>\S+) = (?P<attr_val>\S+)')

        with open(config_file, 'r') as file:
            for line in file:
                # check if line matches main key
                for key,rx in rx_dict.items():
                    match = rx.match(line)
                    if match:
                        param_dictionary[key] = float(match.group(key))
                        break
                # get properties of objects, if objects are found
                for obj, rx in object_dict.items():
                    if match:= rx.match(line):
                        obj_dict = {}
                        line = file.readline()
                        # read all the attributes within the object specification
                        while not end_pattern.match(line):
                            if match := attribute_pattern.match(line):
                                try: # convert to float if possible
                                    obj_dict[match.group('attr_name')] = float(match.group('attr_val'))
                                except ValueError:
                                    obj_dict[match.group('attr_name')] = match.group('attr_val')
                            line = file.readline()
                        if not obj in param_dictionary:
                            param_dictionary[obj] = obj_dict # add the object dictionary to the parameters
                        else:
                            param_dictionary[obj].update(obj_dict) # update in cases where multiple places provide attributes
                        break

        return param_dictionary
