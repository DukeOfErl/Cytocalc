#!/usr/bin/env python3

import unittest
import numpy as np
import pandas as pd
import sys
import os
import io
import tempfile
import warnings
from unittest.mock import patch, mock_open

# Add the src directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from cytocalc.csmparser import CSMParser
from cytocalc.csmframe import CSMFrame
from cytocalc.csmsimulation import CSMSimulation


class TestCSMParser(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        self.parser = CSMParser()
        
        # Sample frame data for testing
        self.sample_frame_data = """% time 50.1000
% report bead
%    class  identity      posX      posY
         1        16    1.2533   -4.8044
         1         1   -3.3290   -3.5797
         1         3   -4.8960   -1.1247
"""
        
        # Sample simulation data with multiple frames
        self.sample_simulation_data = """% frame   167
% time 50.1000
% report bead
%    class  identity      posX      posY
         1        16    1.2533   -4.8044
         1         1   -3.3290   -3.5797
         1         3   -4.8960   -1.1247
% end

% frame   168
% time 50.4000
% report bead
%    class  identity      posX      posY
         1        16    1.1521   -4.7705
         1         1   -3.4640   -3.5412
         1         3   -4.9082   -0.9534
% end
"""
        
        # Sample 3D data
        self.sample_3d_data = """% time 10.5000
% report fiber:position
% some comment line
%    class  identity      posX      posY      posZ
         2        10    1.0000    2.0000    0.5000
         2        11    2.0000    3.0000    1.0000
"""
        
        # Sample fiber data with different structure
        self.sample_fiber_data = """% time 25.0000
% report fiber:position
% some comment line
%    class  identity      posX      posY      posZ
         2         5    0.5000    1.5000    0.2500
         2         6    1.5000    2.5000    0.7500
"""

    def test_init(self):
        """Test CSMParser initialization."""
        parser = CSMParser()
        self.assertIsInstance(parser, CSMParser)

    def test_parse_frame_basic(self):
        """Test basic frame parsing functionality."""
        frame_io = io.StringIO(self.sample_frame_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Verify frame is CSMFrame instance
        self.assertIsInstance(frame, CSMFrame)
        
        # Verify time was parsed correctly
        self.assertAlmostEqual(frame.time, 50.1, places=4)
        
        # Verify data structure
        self.assertIsInstance(frame.data, pd.DataFrame)
        self.assertEqual(len(frame.data), 3)
        
        # Verify columns were parsed
        expected_columns = ['class', 'identity', 'posX', 'posY']
        for col in expected_columns:
            self.assertIn(col, frame.data.columns)
        
        # Verify posZ was added (2D to 3D conversion)
        self.assertIn('posZ', frame.data.columns)
        np.testing.assert_array_equal(frame.data['posZ'], 0.0)

    def test_parse_frame_data_types(self):
        """Test that numeric data is properly converted to appropriate types."""
        frame_io = io.StringIO(self.sample_frame_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Check that class is integer
        self.assertTrue(all(isinstance(x, int) for x in frame.data['class']))
        
        # Check that identity is integer
        self.assertTrue(all(isinstance(x, int) for x in frame.data['identity']))
        
        # Check that coordinates are float
        self.assertTrue(all(isinstance(x, float) for x in frame.data['posX']))
        self.assertTrue(all(isinstance(x, float) for x in frame.data['posY']))
        
        # Verify specific values
        self.assertEqual(frame.data.iloc[0]['class'], 1)
        self.assertEqual(frame.data.iloc[0]['identity'], 16)
        self.assertAlmostEqual(frame.data.iloc[0]['posX'], 1.2533, places=4)
        self.assertAlmostEqual(frame.data.iloc[0]['posY'], -4.8044, places=4)

    def test_parse_frame_3d_data(self):
        """Test parsing of 3D coordinate data."""
        frame_io = io.StringIO(self.sample_3d_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Verify 3D data structure
        self.assertIn('posZ', frame.data.columns)
        self.assertEqual(len(frame.data), 2)
        
        # Verify Z coordinates are parsed correctly
        self.assertAlmostEqual(frame.data.iloc[0]['posZ'], 0.5, places=4)
        self.assertAlmostEqual(frame.data.iloc[1]['posZ'], 1.0, places=4)

    def test_parse_frame_fiber_data(self):
        """Test parsing of fiber data."""
        frame_io = io.StringIO(self.sample_fiber_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Verify frame was parsed correctly
        self.assertAlmostEqual(frame.time, 25.0, places=4)
        self.assertEqual(len(frame.data), 2)
        
        # Verify coordinates
        expected_columns = ['class', 'identity', 'posX', 'posY', 'posZ']
        for col in expected_columns:
            self.assertIn(col, frame.data.columns)

    def test_parse_frame_empty_data(self):
        """Test parsing of frame with no data points."""
        empty_frame = """% time 10.0000
% report bead
%    class  identity      posX      posY
"""
        frame_io = io.StringIO(empty_frame)
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            frame = self.parser.parse_frame(frame_io)
            
            # Verify warning was issued
            self.assertEqual(len(w), 1)
            self.assertIn("No data found", str(w[0].message))
        
        # Verify empty frame structure
        self.assertEqual(len(frame.data), 0)
        self.assertAlmostEqual(frame.time, 10.0, places=4)

    def test_parse_frame_malformed_time(self):
        """Test parsing of frame with missing or malformed time."""
        no_time_frame = """% report bead
%    class  identity      posX      posY
         1         1    1.0000    2.0000
"""
        frame_io = io.StringIO(no_time_frame)
        frame = self.parser.parse_frame(frame_io)
        
        # Time should default to 0 if not found
        self.assertEqual(frame.time, 0)

    def test_parse_frame_no_headers(self):
        """Test parsing of data without column headers."""
        no_header_data = """% time 15.0000
% report fiber:distribution
1 2 3 4 5
6 7 8 9 10
"""
        frame_io = io.StringIO(no_header_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Should still create a frame, but without named columns
        self.assertEqual(len(frame.data), 2)
        self.assertAlmostEqual(frame.time, 15.0, places=4)
        
        # Check that data was parsed correctly even without headers
        # First row should be [1, 2, 3, 4, 5]
        first_row = frame.data.iloc[0].tolist()
        expected_first_row = [1, 2, 3, 4, 5]
        self.assertEqual(first_row, expected_first_row)

    def test_parse_simFile_basic(self):
        """Test parsing of simulation file with multiple frames."""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp_file:
            tmp_file.write(self.sample_simulation_data)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse the simulation file
            simulation = self.parser.parse_simFile(tmp_file_path)
            
            # Verify simulation structure
            self.assertIsInstance(simulation, CSMSimulation)
            self.assertEqual(len(simulation.frames), 2)
            
            # Verify frames are properly ordered by time
            self.assertLessEqual(simulation.frames[0].time, simulation.frames[1].time)
            
            # Verify frame data
            first_frame = simulation.frames[0]
            second_frame = simulation.frames[1]
            
            self.assertAlmostEqual(first_frame.time, 50.1, places=4)
            self.assertAlmostEqual(second_frame.time, 50.4, places=4)
            
            self.assertEqual(len(first_frame.data), 3)
            self.assertEqual(len(second_frame.data), 3)
            
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)

    def test_parse_simFile_nonexistent(self):
        """Test parsing of non-existent file raises appropriate error."""
        with self.assertRaises(FileNotFoundError):
            self.parser.parse_simFile('nonexistent_file.txt')

    def test_parse_frameFile_basic(self):
        """Test parsing of single frame file."""
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp_file:
            tmp_file.write(self.sample_frame_data)
            tmp_file_path = tmp_file.name
        
        try:
            # Parse the frame file
            frame = self.parser.parse_frameFile(tmp_file_path)
            
            # Verify frame structure
            self.assertIsInstance(frame, CSMFrame)
            self.assertAlmostEqual(frame.time, 50.1, places=4)
            self.assertEqual(len(frame.data), 3)
            
        finally:
            # Clean up temporary file
            os.unlink(tmp_file_path)

    def test_parse_frameFile_nonexistent(self):
        """Test parsing of non-existent frame file raises appropriate error."""
        with self.assertRaises(FileNotFoundError):
            self.parser.parse_frameFile('nonexistent_frame.txt')

    def test_generate_data_pattern(self):
        """Test the internal _generate_data_pattern function behavior."""
        # Test with sample data that has mixed types
        mixed_data = """% time 1.0000
% report bead
%    class  identity      posX      posY      mark
         1        16    1.2533   -4.8044  active
         2         1   -3.3290   -3.5797  inactive
"""
        frame_io = io.StringIO(mixed_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Verify mixed data types are handled
        self.assertEqual(len(frame.data), 2)
        expected_columns = ['class', 'identity', 'posX', 'posY', 'mark']
        for col in expected_columns:
            self.assertIn(col, frame.data.columns)
        
        # Check data types
        self.assertTrue(all(isinstance(x, int) for x in frame.data['class']))
        self.assertTrue(all(isinstance(x, float) for x in frame.data['posX']))
        self.assertTrue(all(isinstance(x, str) for x in frame.data['mark']))

    def test_data_consistency_across_frames(self):
        """Test that particle identities remain consistent across frames."""
        # Create simulation data with consistent particles
        consistent_sim_data = """% frame   1
% time 10.0000
% report bead
%    class  identity      posX      posY
         1         5    1.0000    1.0000
         1        10    2.0000    2.0000
% end

% frame   2
% time 20.0000
% report bead
%    class  identity      posX      posY
         1         5    1.1000    1.1000
         1        10    2.1000    2.1000
% end
"""
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as tmp_file:
            tmp_file.write(consistent_sim_data)
            tmp_file_path = tmp_file.name
        
        try:
            simulation = self.parser.parse_simFile(tmp_file_path)
            
            # Check that particle identities are consistent
            frame1_ids = set(simulation.frames[0].data['identity'])
            frame2_ids = set(simulation.frames[1].data['identity'])
            self.assertEqual(frame1_ids, frame2_ids)
            
            # Check that particles moved (positions should be different)
            frame1_pos = simulation.frames[0].data['posX'].iloc[0]
            frame2_pos = simulation.frames[1].data['posX'].iloc[0]
            self.assertNotEqual(frame1_pos, frame2_pos)
            
        finally:
            os.unlink(tmp_file_path)

    def test_whitespace_and_formatting_robustness(self):
        """Test parser handles various whitespace and formatting issues."""
        messy_data = """% time   50.1000   
% report bead     
%    class  identity      posX      posY
    1    16      1.2533     -4.8044
   1      1    -3.3290    -3.5797   
         1         3   -4.8960   -1.1247


"""
        frame_io = io.StringIO(messy_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Should handle messy formatting gracefully
        self.assertEqual(len(frame.data), 3)
        self.assertAlmostEqual(frame.time, 50.1, places=4)

    def test_large_numbers_precision(self):
        """Test parser handles large numbers and maintains precision."""
        precision_data = """% time 100.123456789
% report bead
%    class  identity      posX           posY
         1         1    123456.789012  -987654.321098
         1         2    0.000000001    -0.000000002
"""
        frame_io = io.StringIO(precision_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Check precision is maintained
        self.assertAlmostEqual(frame.time, 100.123456789, places=6)
        self.assertAlmostEqual(frame.data.iloc[0]['posX'], 123456.789012, places=6)
        self.assertAlmostEqual(frame.data.iloc[1]['posY'], -0.000000002, places=9)

    def test_warning_for_malformed_data(self):
        """Test that appropriate warnings are issued for malformed data."""
        malformed_data = """% time 10.0000
% some other report type
no proper headers here
1 2 3 4
"""
        frame_io = io.StringIO(malformed_data)
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            frame = self.parser.parse_frame(frame_io)
            
            # Should have warnings about malformed data
            self.assertGreater(len(w), 0)

    def test_integration_with_csmframe_requirements(self):
        """Test that parsed data meets CSMFrame requirements."""
        frame_io = io.StringIO(self.sample_frame_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Verify CSMFrame was created successfully
        self.assertIsNotNone(frame._npobj)
        self.assertEqual(frame._npobj.shape[1], 3)  # Should be 3D
        self.assertEqual(frame._npobj.shape[0], len(frame.data))
        
        # Test COM computation works
        com = frame.compute_com()
        self.assertEqual(len(com), 3)
        self.assertTrue(np.all(np.isfinite(com)))
        
        # Test radius computation works
        radius = frame.compute_radius()
        self.assertTrue(np.isfinite(radius))
        self.assertGreaterEqual(radius, 0)


class TestCSMParserEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions for CSMParser."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.parser = CSMParser()

    def test_very_large_file_handling(self):
        """Test parser can handle large files without memory issues."""
        # Create a large frame with many particles
        large_frame_data = "% time 1.0000\n% report bead\n%    class  identity      posX      posY\n"
        
        # Add many data rows
        for i in range(10000):
            large_frame_data += f"         1    {i:6d}    {i*0.1:.4f}    {i*0.2:.4f}\n"
        
        frame_io = io.StringIO(large_frame_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Should handle large data efficiently
        self.assertEqual(len(frame.data), 10000)
        self.assertAlmostEqual(frame.time, 1.0, places=4)
        
        # Verify data integrity for first and last rows
        self.assertEqual(frame.data.iloc[0]['identity'], 0)
        self.assertEqual(frame.data.iloc[-1]['identity'], 9999)

    def test_unicode_and_special_characters(self):
        """Test parser handles files with unusual characters gracefully."""
        unicode_data = """% time 50.1000
% report bead  # comment with unicode: αβγ
%    class  identity      posX      posY
         1        16    1.2533   -4.8044
         1         1   -3.3290   -3.5797
"""
        frame_io = io.StringIO(unicode_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Should handle unicode in comments without issues
        self.assertEqual(len(frame.data), 2)

    def test_scientific_notation(self):
        """Test parser handles scientific notation in numeric values."""
        sci_notation_data = """% time 1.0e2
% report bead
%    class  identity      posX        posY
         1         1    1.23e-5     -4.56e10
         1         2    3.14e0       2.71e-1
"""
        frame_io = io.StringIO(sci_notation_data)
        frame = self.parser.parse_frame(frame_io)
        
        # Verify scientific notation is parsed correctly
        self.assertAlmostEqual(frame.time, 100.0, places=4)
        self.assertAlmostEqual(frame.data.iloc[0]['posX'], 1.23e-5, places=8)
        self.assertAlmostEqual(frame.data.iloc[0]['posY'], -4.56e10, places=4)

    def test_empty_file_handling(self):
        """Test parser handles completely empty files."""
        empty_data = ""
        frame_io = io.StringIO(empty_data)
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            frame = self.parser.parse_frame(frame_io)
            
            # Should issue warnings for empty file
            self.assertGreater(len(w), 0)
        
        # Should still return a valid frame
        self.assertIsInstance(frame, CSMFrame)
        self.assertEqual(len(frame.data), 0)


if __name__ == '__main__':
    # Run with verbose output to see test descriptions
    unittest.main(verbosity=2)
