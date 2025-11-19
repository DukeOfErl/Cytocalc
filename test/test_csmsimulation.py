#!/usr/bin/env python3

import unittest
import numpy as np
import pandas as pd
import sys
import os
import warnings

from cytocalc.csmsimulation import CSMSimulation
from cytocalc.csmframe import CSMFrame


def create_test_frame(time, positions):
    """
    Helper function to create a CSMFrame with given time and positions.
    
    Args:
        time: float, time value for the frame
        positions: list of tuples (x, y, z) for particle positions
    
    Returns:
        CSMFrame object with the given data
    """
    df = pd.DataFrame(positions, columns=['posX', 'posY', 'posZ'])
    frame = CSMFrame(df)
    frame.time = time
    return frame


class TestCSMSimulationInit(unittest.TestCase):
    """Test CSMSimulation initialization."""
    
    def test_init_creates_empty_frames_list(self):
        """Test that initialization creates an empty frames list."""
        sim = CSMSimulation()
        self.assertIsInstance(sim.frames, list)
        self.assertEqual(len(sim.frames), 0)
    
    def test_init_creates_empty_params_dict(self):
        """Test that initialization creates an empty params dictionary."""
        sim = CSMSimulation()
        self.assertIsInstance(sim.params, dict)
        self.assertEqual(len(sim.params), 0)


class TestCSMSimulationAddFrame(unittest.TestCase):
    """Test CSMSimulation add_frame method."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sim = CSMSimulation()
    
    def test_add_single_frame(self):
        """Test adding a single frame."""
        frame = create_test_frame(1.0, [(0, 0, 0)])
        self.sim.add_frame(frame)
        
        self.assertEqual(len(self.sim.frames), 1)
        self.assertEqual(self.sim.frames[0].time, 1.0)
    
    def test_add_frames_in_order(self):
        """Test adding frames already in time order."""
        frame1 = create_test_frame(0.0, [(0, 0, 0)])
        frame2 = create_test_frame(1.0, [(1, 0, 0)])
        frame3 = create_test_frame(2.0, [(2, 0, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
        
        times = [f.time for f in self.sim.frames]
        self.assertEqual(times, [0.0, 1.0, 2.0])
    
    def test_add_frames_out_of_order(self):
        """Test that frames are sorted by time when added out of order."""
        frame1 = create_test_frame(2.0, [(2, 0, 0)])
        frame2 = create_test_frame(0.0, [(0, 0, 0)])
        frame3 = create_test_frame(1.0, [(1, 0, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
        
        times = [f.time for f in self.sim.frames]
        self.assertEqual(times, [0.0, 1.0, 2.0])
    
    def test_add_frames_with_duplicate_times(self):
        """Test adding frames with duplicate time values."""
        frame1 = create_test_frame(1.0, [(0, 0, 0)])
        frame2 = create_test_frame(1.0, [(1, 1, 1)])
        frame3 = create_test_frame(1.0, [(2, 2, 2)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
        
        self.assertEqual(len(self.sim.frames), 3)
        times = [f.time for f in self.sim.frames]
        self.assertEqual(times, [1.0, 1.0, 1.0])


class TestCSMSimulationGetNpObject(unittest.TestCase):
    """Test CSMSimulation get_np_object method."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sim = CSMSimulation()
        
        # Add test frames with known positions
        frame1 = create_test_frame(0.0, [(0, 0, 0), (1, 0, 0)])
        frame2 = create_test_frame(1.0, [(0, 1, 0), (1, 1, 0)])
        frame3 = create_test_frame(2.0, [(0, 2, 0), (1, 2, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
    
    def test_get_np_object_all_frames(self):
        """Test getting numpy array for all frames."""
        arr = self.sim.get_np_object(0, None)
        
        # Should be shape (n_frames, n_particles, 3)
        self.assertEqual(arr.shape, (3, 2, 3))
    
    def test_get_np_object_subset_frames(self):
        """Test getting numpy array for subset of frames."""
        arr = self.sim.get_np_object(0, 2)
        
        # Should only include frames 0 and 1
        self.assertEqual(arr.shape, (2, 2, 3))
    
    def test_get_np_object_values(self):
        """Test that numpy array contains correct values."""
        arr = self.sim.get_np_object(0, None)
        
        # Check first frame, first particle
        np.testing.assert_array_equal(arr[0, 0], [0, 0, 0])
        
        # Check second frame, second particle
        np.testing.assert_array_equal(arr[1, 1], [1, 1, 0])
        
        # Check third frame, first particle
        np.testing.assert_array_equal(arr[2, 0], [0, 2, 0])


class TestCSMSimulationComputeMSD(unittest.TestCase):
    """Test CSMSimulation compute_msd method."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sim = CSMSimulation()
    
    def test_compute_msd_simple_linear_motion(self):
        """Test MSD computation for simple linear motion."""
        # Single particle moving linearly in x-direction
        frame1 = create_test_frame(0.0, [(0, 0, 0)])
        frame2 = create_test_frame(1.0, [(1, 0, 0)])
        frame3 = create_test_frame(2.0, [(2, 0, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
        
        msd = self.sim.compute_msd(0, None)
        
        # MSD at t=1.0 should be 1.0^2 = 1.0
        self.assertAlmostEqual(msd[1.0], 1.0, places=6)
        
        # MSD at t=2.0 should be 2.0^2 = 4.0
        self.assertAlmostEqual(msd[2.0], 4.0, places=6)
    
    def test_compute_msd_multiple_particles(self):
        """Test MSD computation with multiple particles."""
        # Two particles, both moving in x-direction
        frame1 = create_test_frame(0.0, [(0, 0, 0), (0, 1, 0)])
        frame2 = create_test_frame(1.0, [(1, 0, 0), (1, 1, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        
        msd = self.sim.compute_msd(0, None)
        
        # Both particles moved 1 unit in x, so MSD = mean([1, 1]) = 1.0
        self.assertAlmostEqual(msd[1.0], 1.0, places=6)
    
    def test_compute_msd_3d_motion(self):
        """Test MSD computation for 3D motion."""
        # Particle moving in 3D
        frame1 = create_test_frame(0.0, [(0, 0, 0)])
        frame2 = create_test_frame(1.0, [(1, 1, 1)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        
        msd = self.sim.compute_msd(0, None)
        
        # MSD = 1^2 + 1^2 + 1^2 = 3.0
        self.assertAlmostEqual(msd[1.0], 3.0, places=6)
    
    def test_compute_msd_subset_frames(self):
        """Test MSD computation for subset of frames."""
        frame1 = create_test_frame(0.0, [(0, 0, 0)])
        frame2 = create_test_frame(1.0, [(1, 0, 0)])
        frame3 = create_test_frame(2.0, [(2, 0, 0)])
        frame4 = create_test_frame(3.0, [(3, 0, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
        self.sim.add_frame(frame4)
        
        # Compute MSD starting from frame 1
        msd = self.sim.compute_msd(1, None)
        
        # Should have 2 time points (t=1.0 and t=2.0 relative to frame 1)
        self.assertEqual(len(msd), 2)


class TestCSMSimulationContractionRate(unittest.TestCase):
    """Test CSMSimulation contraction_rate method."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sim = CSMSimulation()
    
    def test_contraction_rate_linear_decrease(self):
        """Test contraction rate with linearly decreasing radius."""
        # Create frames where radius decreases linearly
        # Radius proportional to (3 - time)
        for t in [0.0, 1.0, 2.0, 3.0]:
            r = 3.0 - t
            # Create two particles symmetrically positioned
            positions = [(r, 0, 0), (-r, 0, 0)]
            frame = create_test_frame(t, positions)
            self.sim.add_frame(frame)
        
        rate = self.sim.contraction_rate(0, None, r_sq=0.5)
        
        # Rate should be negative (contracting)
        self.assertLess(rate, 0)
    
    def test_contraction_rate_warns_low_r_squared(self):
        """Test that warning is issued for low R^2 value."""
        # Create frames with random-ish radii (poor fit)
        for t, r in [(0, 5), (1, 3), (2, 6), (3, 2)]:
            positions = [(r, 0, 0), (-r, 0, 0)]
            frame = create_test_frame(float(t), positions)
            self.sim.add_frame(frame)
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            rate = self.sim.contraction_rate(0, None, r_sq=0.95)
            
            # Should have issued a warning about low R^2
            self.assertGreater(len(w), 0)
            self.assertIn("R-square", str(w[0].message))


class TestCSMSimulationComputeTimeAvgMSD(unittest.TestCase):
    """Test CSMSimulation compute_time_avg_msd method (using freud)."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.sim = CSMSimulation()
    
    def test_compute_time_avg_msd_basic(self):
        """Test time-averaged MSD computation (basic case)."""
        # Create simple trajectory
        frame1 = create_test_frame(0.0, [(0, 0, 0), (1, 0, 0)])
        frame2 = create_test_frame(1.0, [(0, 1, 0), (1, 1, 0)])
        frame3 = create_test_frame(2.0, [(0, 2, 0), (1, 2, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        self.sim.add_frame(frame3)
        
        try:
            msd_vs_time = self.sim.compute_time_avg_msd(0, None)
            
            # Should return a dictionary with time keys
            self.assertIsInstance(msd_vs_time, dict)
            self.assertIn(0.0, msd_vs_time)
            self.assertIn(1.0, msd_vs_time)
            self.assertIn(2.0, msd_vs_time)
        except ImportError:
            self.skipTest("freud not available")
    
    def test_compute_time_avg_msd_with_box(self):
        """Test time-averaged MSD with periodic box."""
        # Create simple trajectory
        frame1 = create_test_frame(0.0, [(0, 0, 0)])
        frame2 = create_test_frame(1.0, [(1, 0, 0)])
        
        self.sim.add_frame(frame1)
        self.sim.add_frame(frame2)
        
        try:
            box_size = [10.0, 10.0, 10.0]
            msd_vs_time = self.sim.compute_time_avg_msd(0, None, box_size=box_size)
            
            # Should return a dictionary
            self.assertIsInstance(msd_vs_time, dict)
        except ImportError:
            self.skipTest("freud not available")


class TestCSMSimulationIntegration(unittest.TestCase):
    """Integration tests for CSMSimulation."""
    
    def test_full_workflow(self):
        """Test a complete workflow: adding frames and computing properties."""
        sim = CSMSimulation()
        
        # Add multiple frames
        for t in range(5):
            positions = [(float(i), float(t), 0) for i in range(3)]
            frame = create_test_frame(float(t), positions)
            sim.add_frame(frame)
        
        # Verify frames were added
        self.assertEqual(len(sim.frames), 5)
        
        # Verify numpy array construction
        arr = sim.get_np_object(0, None)
        self.assertEqual(arr.shape, (5, 3, 3))
        
        # Verify MSD computation
        msd = sim.compute_msd(0, None)
        self.assertEqual(len(msd), 4)  # 4 time differences
    

if __name__ == '__main__':
    # Run with verbose output to see test descriptions
    unittest.main(verbosity=2)
