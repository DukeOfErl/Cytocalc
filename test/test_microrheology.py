#! /usr/bin/env python3
import numpy as np

import cytocalc.microrheology as mr

# run from root of repo
data_dir = "test/testfiles"


def test_gstar_from_MSD_mason():
    radius = 0.0322
    MSD_vs_time = np.loadtxt(
        data_dir + "/microrheology/mason_test_input_MSD.csv", delimiter=","
    )
    times = MSD_vs_time[:, 0]
    msd = MSD_vs_time[:, 1]
    omegas, gstar = mr._msd_to_g_star_mason(times, msd, radius)
    # np.savetxt('gstar.txt',gstar,"%.4e")
    gstar_expected = np.loadtxt(
        data_dir + "/microrheology/mason_test_expected_gstar.csv", dtype=complex
    )
    np.testing.assert_allclose(gstar, gstar_expected, rtol=1e-03)


# if __name__ == "__main__":
#     test_gstar_from_MSD_mason()
