#! /usr/bin/env python3

import os
import re
import warnings
import cytoframe
import pandas as pd

class CSMParser:
    """
    Parses the cytosim trajectory file for a given frame
    Returns an extended DataFrame object (CytoFrame)
    """
    def _find_config(file):
        """ Finds configuration.cym file (if it exists) """
        dir_path = os.path.dirname(file)
        config_file = os.path.join(dir_path, "configuration.cym")
        if os.path.isfile(config_file):
            return config_file
        else:
            warnings.warn("No configuration files found")
            return False

    def _config_parse(file):
        """ Parses configuration file using regex to get params """
        # construct a regex dictionary
        rx_dict = {
                'motor_count':re.compile(r'new (?P<motor_count>\d+) couple motor')
                }
        # parse each line to obtain properties
        def _parse_line(line):
            for key,rx in rx_dict.items():
                match = rx.search(line)
                if match:
                    return key, match
            return None, None # no match

        with open(file, 'r') as file_object:
            param_dictionary = {}
            for line in file_object:
                key, match = _parse_line(line)
                if key in rx_dict: # set the simulation parameters
                    param_dictionary[key] = float(match.group(key))

        return param_dictionary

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
            comment_pattern = re.compile(r'^%')

            for line in file_object:
                # extra data if match
                if data_pattern.match(line):
                    filament_pos += 1 # position on the filament
                    match = data_pattern.match(line)
                    filament_no = match.group('filament')
                    xpos = match.group('xpos')
                    ypos = match.group('ypos')
                    curv = match.group('curv')
                    data_dict[(filament_no, filament_pos)] = [xpos,ypos,curv]

                # parse comments
                elif comment_pattern.match(line):
                    time_pattern = re.compile(r'% time (?P<time>\d+\.\d+)')
                    filament_start = re.compile(r'% + fiber f\d:\d+')
                    if (filament_start.search(line)):
                        filament_pos = 0
                    elif (time_pattern.search(line)):
                        time = float(time_pattern.search(line).group('time'))

        # convert data_dict into a CytoFrame object
        mux = pd.MultiIndex.from_tuples(data_dict.keys())
        frame_data = pd.DataFrame(list(data_dict.values()), index=mux)

        # check if configuration file exists and attempt to parse
        if CSMParser._find_config(file):
            config_file = CSMParser._find_config(file)
            param_dict = CSMParser._config_parse(config_file)

        # append cytoframe attributes
        frame_data.csm.time = time
        print(param_dict)
        for key, value in param_dict.items():
            setattr(frame_data.csm, key, value)

        return frame_data
