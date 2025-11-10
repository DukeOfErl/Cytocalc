#!/usr/bin/env python3

import unittest
import numpy as np
import pandas as pd
import sys
import os
import time
import gc

# Optional import for memory testing
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False
    psutil = None

# Add the src directory to the path so we can import the module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from cytocalc.csmframe import CSMFrame


class TestCSMFrame(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create a sample 3D dataframe
        self.sample_data_3d = pd.DataFrame({
            'posX': [0.0, 1.0, 2.0, 3.0],
            'posY': [0.0, 1.0, 2.0, 3.0],
            'posZ': [0.0, 0.5, 1.0, 1.5],
            'identity': [0, 1, 2, 3]
        })
        
        # Create a sample 2D dataframe (no posZ)
        self.sample_data_2d = pd.DataFrame({
            'posX': [0.0, 1.0, 2.0],
            'posY': [0.0, 1.0, 2.0],
            'identity': [0, 1, 2]
        })
        
        # Create a sample 1D dataframe (only posX)
        self.sample_data_1d = pd.DataFrame({
            'posX': [0.0, 1.0, 2.0],
            'identity': [0, 1, 2]
        })
        
        # Create dataframe without position columns
        self.sample_data_no_pos = pd.DataFrame({
            'identity': [0, 1, 2],
            'fiber1': [3, 1, 2]
        })

    def test_init_3d_data(self):
        """Test initialization with 3D position data."""
        frame = CSMFrame(self.sample_data_3d)
        
        self.assertIsInstance(frame.data, pd.DataFrame)
        self.assertEqual(len(frame.data), 4)
        self.assertIsNone(frame.time)
        self.assertIsNotNone(frame._npobj)
        
    def test_init_2d_data(self):
        """Test initialization with 2D position data (should add posZ=0)."""
        frame = CSMFrame(self.sample_data_2d)
        
        # Should automatically add posZ column with zeros
        self.assertIn('posZ', frame.data.columns)
        np.testing.assert_array_equal(frame.data['posZ'], [0, 0, 0])
        
    def test_init_1d_data(self):
        """Test initialization with 1D position data (should add posY=0, posZ=0)."""
        frame = CSMFrame(self.sample_data_1d)
        
        # Should automatically add posY and posZ columns with zeros
        self.assertIn('posY', frame.data.columns)
        self.assertIn('posZ', frame.data.columns)
        np.testing.assert_array_equal(frame.data['posY'], [0, 0, 0])
        np.testing.assert_array_equal(frame.data['posZ'], [0, 0, 0])
        
    def test_init_no_position_data(self):
        """Test initialization with data lacking position columns."""
        frame = CSMFrame(self.sample_data_no_pos)
        
        # _npobj should be None when no posX column
        self.assertIsNone(frame._npobj)
        
    def test_get_pos_nparray_3d(self):
        """Test _get_pos_nparray with 3D data."""
        frame = CSMFrame(self.sample_data_3d)
        
        expected = np.array([
            [0.0, 0.0, 0.0],
            [1.0, 1.0, 0.5],
            [2.0, 2.0, 1.0],
            [3.0, 3.0, 1.5]
        ])
        
        np.testing.assert_array_almost_equal(frame._npobj, expected)
        
    def test_get_pos_nparray_2d(self):
        """Test _get_pos_nparray with 2D data (posZ should be added as 0)."""
        frame = CSMFrame(self.sample_data_2d)
        
        expected = np.array([
            [0.0, 0.0, 0.0],
            [1.0, 1.0, 0.0],
            [2.0, 2.0, 0.0]
        ])
        
        np.testing.assert_array_almost_equal(frame._npobj, expected)
        
    def test_compute_com_3d(self):
        """Test center of mass calculation with 3D data."""
        frame = CSMFrame(self.sample_data_3d)
        com = frame.compute_com()
        
        expected_com = np.array([1.5, 1.5, 0.75])  # mean of each dimension
        np.testing.assert_array_almost_equal(com, expected_com)
        
    def test_compute_com_2d(self):
        """Test center of mass calculation with 2D data."""
        frame = CSMFrame(self.sample_data_2d)
        com = frame.compute_com()
        
        expected_com = np.array([1.0, 1.0, 0.0])  # mean of each dimension
        np.testing.assert_array_almost_equal(com, expected_com)
        
    def test_compute_radius_symmetric(self):
        """Test radius calculation with symmetric data."""
        # Create symmetric data around origin
        symmetric_data = pd.DataFrame({
            'posX': [-1.0, 1.0, 0.0, 0.0],
            'posY': [0.0, 0.0, -1.0, 1.0],
            'posZ': [0.0, 0.0, 0.0, 0.0]
        })
        
        frame = CSMFrame(symmetric_data)
        radius = frame.compute_radius()
        
        # For points at distance 1 from COM at origin, radius should be sqrt(2)
        expected_radius = np.sqrt(2.0)
        self.assertAlmostEqual(radius, expected_radius, places=10)
        
    def test_compute_radius_single_point(self):
        """Test radius calculation with single point."""
        single_point_data = pd.DataFrame({
            'posX': [5.0],
            'posY': [3.0],
            'posZ': [1.0]
        })
        
        frame = CSMFrame(single_point_data)
        radius = frame.compute_radius()
        
        # Single point should have radius 0
        self.assertAlmostEqual(radius, 0.0, places=10)
        
    def test_time_attribute(self):
        """Test that time attribute can be set and accessed."""
        frame = CSMFrame(self.sample_data_3d)
        
        # Initially None
        self.assertIsNone(frame.time)
        
        # Can be set
        frame.time = 10.5
        self.assertEqual(frame.time, 10.5)
               
    def test_empty_dataframe(self):
        """Test behavior with empty dataframe."""
        empty_data = pd.DataFrame(columns=['posX', 'posY', 'posZ'])
        frame = CSMFrame(empty_data)
        
        self.assertEqual(len(frame.data), 0)
        self.assertEqual(frame._npobj.shape, (0, 3))
        
        # COM and radius should raise ValueError for empty data
        with self.assertRaises(ValueError):
            frame.compute_com()
            
        with self.assertRaises(ValueError):
            frame.compute_radius()
            
    def test_missing_values(self):
        """Test behavior with NaN values in position data."""
        data_with_nan = pd.DataFrame({
            'posX': [0.0, 1.0, np.nan],
            'posY': [0.0, np.nan, 2.0],
            'posZ': [0.0, 1.0, 2.0]
        })
        
        frame = CSMFrame(data_with_nan)
        
        # Should handle NaN values (behavior depends on pandas/numpy handling)
        # This test documents current behavior
        self.assertTrue(np.any(np.isnan(frame._npobj)))

    def test_very_large_dataset(self):
        """Test with very large datasets for performance and memory handling."""
        # Create a large dataset (10,000 points)
        np.random.seed(42)  # For reproducible tests
        large_data = pd.DataFrame({
            'posX': np.random.rand(10000),
            'posY': np.random.rand(10000),
            'posZ': np.random.rand(10000),
            'identity': range(10000)
        })
        
        # Should not crash or have memory issues
        frame = CSMFrame(large_data)
        self.assertEqual(len(frame.data), 10000)
        self.assertEqual(frame._npobj.shape, (10000, 3))
        
        # Should be able to compute COM and radius without issues
        com = frame.compute_com()
        self.assertEqual(len(com), 3)
        self.assertTrue(np.all(np.isfinite(com)))
        
        radius = frame.compute_radius()
        self.assertTrue(np.isfinite(radius))
        self.assertGreater(radius, 0)

    def test_extreme_coordinate_values(self):
        """Test with very large/small coordinate values."""
        extreme_data = pd.DataFrame({
            'posX': [1e10, -1e10, 1e-10, 0.0],
            'posY': [1e10, -1e10, 1e-10, 0.0],
            'posZ': [1e10, -1e10, 1e-10, 0.0],
            'identity': [0, 1, 2, 3]
        })
        
        frame = CSMFrame(extreme_data)
        
        # Should handle extreme values without overflow/underflow
        com = frame.compute_com()
        self.assertEqual(len(com), 3)
        self.assertTrue(np.all(np.isfinite(com)))
        
        # COM should be close to zero due to symmetry
        np.testing.assert_array_almost_equal(com, [0.0, 0.0, 0.0], decimal=5)
        
        radius = frame.compute_radius()
        self.assertTrue(np.isfinite(radius))
        self.assertGreater(radius, 0)

    def test_identical_coordinates(self):
        """Test behavior when all points have identical coordinates."""
        identical_data = pd.DataFrame({
            'posX': [5.0, 5.0, 5.0, 5.0],
            'posY': [3.0, 3.0, 3.0, 3.0],
            'posZ': [1.0, 1.0, 1.0, 1.0],
            'identity': [0, 1, 2, 3]
        })
        
        frame = CSMFrame(identical_data)
        
        # COM should be at the common point
        com = frame.compute_com()
        expected_com = np.array([5.0, 3.0, 1.0])
        np.testing.assert_array_almost_equal(com, expected_com)
        
        # Radius should be 0 since all points are at the same location
        radius = frame.compute_radius()
        self.assertAlmostEqual(radius, 0.0, places=10)

    def test_very_small_coordinates(self):
        """Test with very small coordinate values close to machine precision."""
        small_data = pd.DataFrame({
            'posX': [1e-15, -1e-15, 2e-15],
            'posY': [1e-15, -1e-15, 2e-15],
            'posZ': [1e-15, -1e-15, 2e-15],
            'identity': [0, 1, 2]
        })
        
        frame = CSMFrame(small_data)
        
        # Should handle very small values
        com = frame.compute_com()
        self.assertTrue(np.all(np.isfinite(com)))
        
        radius = frame.compute_radius()
        self.assertTrue(np.isfinite(radius))
        self.assertGreaterEqual(radius, 0)

    def test_maximum_integer_coordinates(self):
        """Test with maximum integer coordinate values."""
        max_int_data = pd.DataFrame({
            'posX': [np.iinfo(np.int64).max, np.iinfo(np.int64).min, 0],
            'posY': [np.iinfo(np.int64).max, np.iinfo(np.int64).min, 0],
            'posZ': [np.iinfo(np.int64).max, np.iinfo(np.int64).min, 0],
            'identity': [0, 1, 2]
        })
        
        frame = CSMFrame(max_int_data)
        
        # Should convert to float and handle without overflow
        self.assertEqual(frame._npobj.dtype, np.float64)
        
        com = frame.compute_com()
        self.assertTrue(np.all(np.isfinite(com)))
        
        # COM should be close to zero due to symmetry
        expected_com = np.array([np.iinfo(np.int64).max/3 + np.iinfo(np.int64).min/3, 
                                np.iinfo(np.int64).max/3 + np.iinfo(np.int64).min/3,
                                np.iinfo(np.int64).max/3 + np.iinfo(np.int64).min/3])
        np.testing.assert_array_almost_equal(com, expected_com, decimal=0)


class TestCSMFramePerformance(unittest.TestCase):
    """Performance tests for CSMFrame operations."""
    
    def setUp(self):
        """Set up performance test fixtures."""
        np.random.seed(42)  # For reproducible tests
        
        # Small dataset for baseline
        self.small_data = pd.DataFrame({
            'posX': np.random.rand(100),
            'posY': np.random.rand(100),
            'posZ': np.random.rand(100),
            'identity': range(100)
        })
        
        # Medium dataset
        self.medium_data = pd.DataFrame({
            'posX': np.random.rand(10000),
            'posY': np.random.rand(10000),
            'posZ': np.random.rand(10000),
            'identity': range(10000)
        })
        
        # Large dataset
        self.large_data = pd.DataFrame({
            'posX': np.random.rand(100000),
            'posY': np.random.rand(100000),
            'posZ': np.random.rand(100000),
            'identity': range(100000)
        })
    
    def test_initialization_performance(self):
        """Test initialization time for different dataset sizes."""
        datasets = [
            ("small", self.small_data, 100),
            ("medium", self.medium_data, 10000),
            ("large", self.large_data, 100000)
        ]
        
        for name, data, expected_size in datasets:
            with self.subTest(dataset=name, size=expected_size):
                start_time = time.perf_counter()
                frame = CSMFrame(data)
                end_time = time.perf_counter()
                
                init_time = end_time - start_time
                
                # Verify the frame was created correctly
                self.assertEqual(len(frame.data), expected_size)
                self.assertEqual(frame._npobj.shape, (expected_size, 3))
                
                # Performance expectations (adjust based on your requirements)
                if name == "small":
                    self.assertLess(init_time, 0.01)  # < 10ms for small dataset
                elif name == "medium":
                    self.assertLess(init_time, 0.1)   # < 100ms for medium dataset
                elif name == "large":
                    self.assertLess(init_time, 1.0)   # < 1s for large dataset
                
                print(f"{name} dataset ({expected_size} points) initialization: {init_time:.4f}s")
    
    def test_compute_com_performance(self):
        """Test center of mass computation performance."""
        datasets = [
            ("small", self.small_data, 100),
            ("medium", self.medium_data, 10000),
            ("large", self.large_data, 100000)
        ]
        
        for name, data, expected_size in datasets:
            with self.subTest(dataset=name, size=expected_size):
                frame = CSMFrame(data)
                
                # Time multiple COM computations to get stable measurement
                n_iterations = 10 if name != "large" else 3
                
                start_time = time.perf_counter()
                for _ in range(n_iterations):
                    com = frame.compute_com()
                end_time = time.perf_counter()
                
                avg_time = (end_time - start_time) / n_iterations
                
                # Verify COM is computed correctly
                self.assertEqual(len(com), 3)
                self.assertTrue(np.all(np.isfinite(com)))
                
                # Performance expectations
                if name == "small":
                    self.assertLess(avg_time, 0.001)  # < 1ms
                elif name == "medium":
                    self.assertLess(avg_time, 0.01)   # < 10ms
                elif name == "large":
                    self.assertLess(avg_time, 0.1)    # < 100ms
                
                print(f"{name} dataset COM computation: {avg_time:.4f}s (avg of {n_iterations} runs)")
    
    def test_compute_radius_performance(self):
        """Test radius computation performance."""
        datasets = [
            ("small", self.small_data, 100),
            ("medium", self.medium_data, 10000),
            ("large", self.large_data, 100000)
        ]
        
        for name, data, expected_size in datasets:
            with self.subTest(dataset=name, size=expected_size):
                frame = CSMFrame(data)
                
                # Time multiple radius computations
                n_iterations = 10 if name != "large" else 3
                
                start_time = time.perf_counter()
                for _ in range(n_iterations):
                    radius = frame.compute_radius()
                end_time = time.perf_counter()
                
                avg_time = (end_time - start_time) / n_iterations
                
                # Verify radius is computed correctly
                self.assertTrue(np.isfinite(radius))
                self.assertGreaterEqual(radius, 0)
                
                # Performance expectations (radius computation is more expensive due to distance calculations)
                if name == "small":
                    self.assertLess(avg_time, 0.01)   # < 10ms
                elif name == "medium":
                    self.assertLess(avg_time, 0.1)    # < 100ms
                elif name == "large":
                    self.assertLess(avg_time, 2.0)    # < 2s
                
                print(f"{name} dataset radius computation: {avg_time:.4f}s (avg of {n_iterations} runs)")
    
    def test_memory_efficiency(self):
        """Test memory usage and efficiency."""
        if not HAS_PSUTIL:
            self.skipTest("psutil not available for memory testing")
        
        # Get initial memory usage
        process = psutil.Process()
        initial_memory = process.memory_info().rss / (1024 * 1024)  # MB
        
        # Create multiple frames and check memory growth
        frames = []
        memory_measurements = []
        
        for i in range(5):
            # Create a reasonably large dataset
            data = pd.DataFrame({
                'posX': np.random.rand(50000),
                'posY': np.random.rand(50000),
                'posZ': np.random.rand(50000),
                'identity': range(50000)
            })
            
            frame = CSMFrame(data)
            frames.append(frame)
            
            current_memory = process.memory_info().rss / (1024 * 1024)
            memory_measurements.append(current_memory - initial_memory)
        
        # Memory growth should be roughly linear with number of frames
        # Each frame with 50k points should use approximately the same amount of memory
        memory_per_frame = memory_measurements[-1] / len(frames)
        
        print(f"Memory usage: {memory_measurements[-1]:.1f}MB for {len(frames)} frames")
        print(f"Average memory per frame: {memory_per_frame:.1f}MB")
        
        # Clean up
        del frames
        gc.collect()
        
        # Memory should be reasonable (adjust based on your system)
        self.assertLess(memory_per_frame, 50)  # < 50MB per frame with 50k points
    
    def test_repeated_operations_efficiency(self):
        """Test efficiency of repeated operations on the same frame."""
        frame = CSMFrame(self.medium_data)
        
        # Test that repeated COM calculations don't degrade performance
        n_iterations = 100
        
        start_time = time.perf_counter()
        for _ in range(n_iterations):
            com = frame.compute_com()
        end_time = time.perf_counter()
        
        total_time = end_time - start_time
        avg_time = total_time / n_iterations
        
        print(f"Repeated COM operations: {avg_time:.6f}s per operation ({n_iterations} iterations)")
        
        # Should maintain consistent performance
        self.assertLess(avg_time, 0.01)  # < 10ms per operation
        
        # Test repeated radius calculations
        start_time = time.perf_counter()
        for _ in range(n_iterations // 10):  # Fewer iterations for more expensive operation
            radius = frame.compute_radius()
        end_time = time.perf_counter()
        
        total_time = end_time - start_time
        avg_time = total_time / (n_iterations // 10)
        
        print(f"Repeated radius operations: {avg_time:.6f}s per operation ({n_iterations // 10} iterations)")
        
        # Should maintain reasonable performance
        self.assertLess(avg_time, 0.1)  # < 100ms per operation
    
    def test_scalability(self):
        """Test how operations scale with dataset size."""
        sizes = [1000, 5000, 10000, 20000, 50000]
        com_times = []
        radius_times = []
        
        for size in sizes:
            # Create dataset of specific size
            data = pd.DataFrame({
                'posX': np.random.rand(size),
                'posY': np.random.rand(size),
                'posZ': np.random.rand(size),
                'identity': range(size)
            })
            
            frame = CSMFrame(data)
            
            # Time COM computation
            start_time = time.perf_counter()
            for _ in range(5):  # Average over 5 runs
                com = frame.compute_com()
            com_time = (time.perf_counter() - start_time) / 5
            com_times.append(com_time)
            
            # Time radius computation
            start_time = time.perf_counter()
            for _ in range(3):  # Average over 3 runs
                radius = frame.compute_radius()
            radius_time = (time.perf_counter() - start_time) / 3
            radius_times.append(radius_time)
            
            print(f"Size {size:5d}: COM {com_time:.4f}s, Radius {radius_time:.4f}s")
        
        # COM should scale linearly O(n)
        # For sizes from 1k to 50k (50x increase), time should not increase by more than ~100x
        com_ratio = com_times[-1] / com_times[0]
        size_ratio = sizes[-1] / sizes[0]
        
        # COM scaling should be close to linear
        self.assertLess(com_ratio, size_ratio * 2)  # Allow 2x overhead for scaling
        
        # Radius computation is O(n) for computing distances, so similar expectation
        radius_ratio = radius_times[-1] / radius_times[0]
        self.assertLess(radius_ratio, size_ratio * 3)  # Allow 3x overhead for radius computation


class TestCSMFrameIntegration(unittest.TestCase):
    """Integration tests for CSMFrame with real Cytosim data and parser integration."""
    
    def setUp(self):
        """Set up integration test fixtures."""
        # Path to real Cytosim test data
        self.test_data_dir = os.path.join(os.path.dirname(__file__), 'testfiles', 'reportFiles')
        self.bead_file = os.path.join(self.test_data_dir, 'report_bead2D.txt')
        
        # Import parser here to avoid circular imports at module level
        from cytocalc.csmparser import CSMParser
        self.parser = CSMParser()
    
    def test_real_cytosim_data_integration(self):
        """Test complete integration with real Cytosim data file."""
        # Verify test file exists
        self.assertTrue(os.path.exists(self.bead_file), f"Test file not found: {self.bead_file}")
        
        # Parse the simulation file to get multiple frames
        simulation = self.parser.parse_simFile(self.bead_file)
        
        # Verify we got frames
        self.assertGreater(len(simulation.frames), 0, "Should have parsed at least one frame")
        
        # Test first frame
        first_frame = simulation.frames[0]
        self.assertIsInstance(first_frame, CSMFrame)
        
        # Verify frame has expected structure
        self.assertIsInstance(first_frame.data, pd.DataFrame)
        self.assertGreater(len(first_frame.data), 0, "Frame should contain data points")
        
        # Verify expected columns exist (from the test file we know it has class, identity, posX, posY)
        expected_columns = ['class', 'identity', 'posX', 'posY']
        for col in expected_columns:
            self.assertIn(col, first_frame.data.columns, f"Missing expected column: {col}")
        
        # Verify position data was processed correctly (should add posZ=0 for 2D data)
        self.assertIn('posZ', first_frame.data.columns, "posZ should be added for 2D data")
        np.testing.assert_array_equal(first_frame.data['posZ'], 0.0, 
                                      "posZ should be 0 for 2D data")
        
        # Verify numpy position array was created
        self.assertIsNotNone(first_frame._npobj, "Position array should be created")
        self.assertEqual(first_frame._npobj.shape[1], 3, "Position array should be 3D")
        self.assertEqual(first_frame._npobj.shape[0], len(first_frame.data), 
                        "Position array should match data length")
        
        # Test time attribute was set correctly (from file: time 50.1000)
        self.assertIsNotNone(first_frame.time, "Time should be parsed and set")
        self.assertAlmostEqual(first_frame.time, 50.1, places=4, msg="Time should match file content")
        
        # Test COM computation on real data
        com = first_frame.compute_com()
        self.assertEqual(len(com), 3, "COM should be 3D")
        self.assertTrue(np.all(np.isfinite(com)), "COM should contain finite values")
        
        # Verify COM is reasonable (should be within the bounds of the data)
        # Convert position data to numeric if it's stored as strings
        pos_x_numeric = pd.to_numeric(first_frame.data['posX'], errors='coerce')
        pos_y_numeric = pd.to_numeric(first_frame.data['posY'], errors='coerce')
        
        x_min, x_max = pos_x_numeric.min(), pos_x_numeric.max()
        y_min, y_max = pos_y_numeric.min(), pos_y_numeric.max()
        
        self.assertGreaterEqual(com[0], x_min, "COM X should be within data bounds")
        self.assertLessEqual(com[0], x_max, "COM X should be within data bounds")
        self.assertGreaterEqual(com[1], y_min, "COM Y should be within data bounds")
        self.assertLessEqual(com[1], y_max, "COM Y should be within data bounds")
        self.assertAlmostEqual(com[2], 0.0, places=10, msg="COM Z should be 0 for 2D data")
        
        # Test radius computation on real data
        radius = first_frame.compute_radius()
        self.assertTrue(np.isfinite(radius), "Radius should be finite")
        self.assertGreater(radius, 0, "Radius should be positive for real data with spread")
        
        # Test multiple frames for temporal consistency
        if len(simulation.frames) > 1:
            second_frame = simulation.frames[1]
            
            # Verify time progression
            self.assertGreater(second_frame.time, first_frame.time, 
                             "Time should increase between frames")
            
            # Verify data consistency
            self.assertEqual(len(second_frame.data.columns), len(first_frame.data.columns),
                           "All frames should have same column structure")
            
            # Test that particle identities are consistent (same particles in each frame)
            first_identities = set(first_frame.data['identity'])
            second_identities = set(second_frame.data['identity'])
            self.assertEqual(first_identities, second_identities,
                           "Particle identities should be consistent across frames")
        
        # Test data immutability (modifications to original data shouldn't affect frame)
        original_posX = first_frame.data['posX'].copy()
        first_frame.data['posX'] = first_frame.data['posX'] + 1000  # Large modification
        
        # COM should remain the same because _npobj was copied during initialization
        new_com = first_frame.compute_com()
        np.testing.assert_array_equal(com, new_com, 
                                      "COM should be unaffected by data modifications")
        
        print(f"Integration test completed successfully:")
        print(f"  - Parsed {len(simulation.frames)} frames")
        print(f"  - First frame: {len(first_frame.data)} particles at time {first_frame.time}")
        print(f"  - Center of mass: [{com[0]:.3f}, {com[1]:.3f}, {com[2]:.3f}]")
        print(f"  - Network radius: {radius:.3f}")


if __name__ == '__main__':
    unittest.main()
