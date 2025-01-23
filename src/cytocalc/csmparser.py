#! /usr/bin/env python3
# Contains classes CSMParser (for parsing trajectory file: report####.txt)
# and CYMParser (for parsing simulation parameters: configurations.cym)

import os
import re
import io
import warnings
import sys
from cytocalc.csmframe import CSMFrame
from cytocalc.csmsimulation import CSMSimulation
import pandas as pd

class CSMParser:
    """
    Parses the cytosim trajectory file for a given frame
    Returns an extended DataFrame object (CSMFrame)
    """
    def __init__(self):
        pass
    def parse_frameFile(self,filename):
        with open(filename, 'r') as frame:
            csmframe = self.parse_frame(frame)
        return csmframe

    def parse_simFile(self,filename):
        """
        Parses cytosim trajectory file generated using `report`

        Returns a CSMSimulation
        """
        sim = CSMSimulation()
        if not os.path.isfile(filename):
            raise FileNotFoundError(f"The file '{filename}' does not exist or is not a file. The function '{sys._getframe().f_code.co_name}' requires a cytosim report (rather than reportF).")
        with open(filename, 'r') as file_object:
            for line in file_object:
                if line.startswith('% frame'):
                    frame_data = ""
                    line = file_object.readline()
                    while not line.startswith('% end'):
                        frame_data+=line
                        line = file_object.readline()
                    frame_data = io.StringIO(frame_data)
                    sim.add_frame(self.parse_frame(frame_data))
        return sim

    def parse_frame(self,frame_data):
        """ Parses the cytosim trajectory file """
        data_list = [] # list to store the dataframe object
        time = 0

        def _generate_data_pattern(*args):
            """
            generates a compiled regex to parse data
            such that match.group(arg) returns the value
            of the corresponding arg
            """
            arg_string = r''
            for arg in args:
                arg_string += r'\s*'
                arg_string += r'(?P<' + arg + r'>\S+)'
            arg_string += r'\n'
            return re.compile(arg_string)

        # define the regex patterns
        data_pattern = None # read from file
        has_columns = True
        data_args = []
        time_pattern = re.compile(r'% time (?P<time>\d+\.\d+)')

        indexLine = 0
        for line in frame_data:
            if match := time_pattern.search(line): # obtain frame time
                time = float(match.group('time'))

            if data_pattern == None and has_columns:
                if indexLine == 1:
                    data_args = line.split()
                    data_args.remove(r'%')
                    data_pattern = _generate_data_pattern(*data_args)
                    indexLine = 0

                if indexLine == 2:
                    indexLine = 1

                if line.startswith('% report'):
                    # the line following this line contains
                    # the data arguments (posX,posY etc.)
                    indexLine = 1

                if line.startswith(('% report fiber:position', '% report fiber\n')):
                    indexLine = 2

                if line.startswith('% report fiber:distribution'):
                    has_columns = False

            # extract data if match
            elif not line.startswith('%'):
                if not line.isspace():
                    data_vals = line.split()
                    data_list.append(data_vals)

            # parse comments
            elif line.startswith('%   fiber f'):
                filament_pos = 0

        # convert data_dict into a CSMFrame object
        frame_data = pd.DataFrame(data_list)
        if data_args:
            frame_data.columns = data_args

        frame = CSMFrame(frame_data)
        # append csmframe attributes
        frame.time = time
        return frame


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
