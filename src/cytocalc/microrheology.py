"""Functions for extracting viscoelasticity from microrheology measurements"""

import numpy as np
import numpy.typing as npt
from derivative import dxdt


def msd_to_g_star(
    times: npt.NDArray[float],
    msd: npt.NDArray[float],
    radius: float,
    viscosity: float = 0,
    method: str = "evans",
    **kwargs,
) -> (npt.NDArray[float], npt.NDArray[complex]):
    """
    Extracts Complex Shear Modulus G* (in Pa) from the MSD of a probe.

    Mason's method: Approximate G* using a truncated power-law expansion. Ref: :func:`_msd_to_g_star_mason`

    1. Mason, T. G. Estimating the viscoelastic moduli of complex fluids using the generalized Stokes–Einstein equation. Rheol. Acta 39, 371–378 (2000).

    Evans' method: Extract G* using a DTFT on the creep compliance J(t). Ref: :func:`_msd_to_g_star_mason`

    2. Evans, R. M. L., Tassieri, M., Auhl, D. & Waigh, T. A. Direct conversion of rheological compliance measurements into storage and loss moduli. Phys. Rev. E 80, 012501 (2009).

    :param times: npt.NDArray[float], an array of timepoints (unit: s)
    :param msd: npt.NDArray[float], an array of MSD values (unit: um^2)
    :param radius: float, radius of the bead (unit: um)
    :param viscosity: (for Evans' method only) float, viscosity of medium (unit: pN.s/um^2)
    :param method: str, method to use for extracting G*. Must be one of ["evans", "mason"]
    :returns: npt.NDArray[float], npt.NDArray[complex], an array of omegas (unit: Hz), an array of G* (G' + iG'') (unit: Pa)
    """
    match method:
        case "evans":
            omegas, g_star = _msd_to_g_star_evans(
                times, msd, radius, viscosity, **kwargs
            )
        case "mason":
            omegas, g_star = _msd_to_g_star_mason(times, msd, radius, **kwargs)
        case _:
            raise ValueError("Method Unknown: Failed to convert MSD to G*")
    return omegas, g_star


def _msd_to_g_star_evans(
    times: npt.NDArray[float],
    msd: npt.NDArray[float],
    radius: float,
    viscosity: float = 1,
    **kwargs,
) -> (npt.NDArray[float], npt.NDArray[complex]):
    """
    Extract G* from MSD using Evans' method
    """
    omegas = []
    g_star = []

    msd = msd[np.where(times > 0)]
    times = times[times > 0]

    def interpolate(times_array, msd_array, subdiv=20):
        """
        Interpolate values of MSD between two timepoints
        such that there are $subdiv extra points between
        them. Interp is linear.
        """
        new_arr_len = times_array.size * (subdiv + 1) - subdiv
        new_times = np.linspace(times_array[0], times_array[-1], num=new_arr_len)
        new_msd = np.interp(new_times, times_array, msd_array)
        return new_times, new_msd

    def elongate(times_array, msd_array, threshold=40, steps=400):
        """
        Elongate the array based on the final slope of the MSD
        """
        slope = (msd_array[-1] - msd_array[-1 - threshold]) / (
            times_array[-1] - times_array[-1 - threshold]
        )
        del_t = times_array[-1] - times_array[-2]

        extended_times = np.linspace(
            times_array[-1] + del_t, times_array[-1] + steps * del_t, steps
        )
        extended_msd = np.linspace(
            msd_array[-1] + slope * del_t, msd_array[-1] + steps * slope * del_t, steps
        )
        return np.concatenate((times_array, extended_times)), np.concatenate(
            (msd_array, extended_msd)
        )

    def init_value_interp(times_array, msd_array):
        """
        Add a point at 0 by extrapolating
        from first two data points
        """
        init_time = times_array[0]
        init_slope = (msd_array[1] - msd_array[0]) / (times_array[1] - times_array[0])
        new_times = np.concatenate(([0], times_array))
        new_msd = np.concatenate(([msd_array[0] - init_slope * init_time], msd_array))
        return new_times, new_msd

    new_times, new_msd = init_value_interp(*interpolate(*elongate(times, msd)))
    omegas = 1 / times
    kT = 0.0042  # pN.um
    J = (np.pi * radius / kT) * new_msd  # in units

    def construct_slope_array(times_array, J_array):
        A = np.zeros(J_array.size + 1)
        for k in list(range(1, J_array.size)):
            A[k] = (J_array[k] - J_array[k - 1]) / (times_array[k] - times_array[k - 1])
        A[-1] = A[-2]
        return A

    def get_GstarMSD(times, Jave):
        NT = len(times)  # times is from 0 to Tmax
        threshold = 1
        eta = np.mean(
            [
                (times[i] - times[i - 1]) / (Jave[i] - Jave[i - 1])
                for i in range(NT - threshold, NT)
            ]
        )

        t = times[1:]

        J0 = Jave[0]
        J = Jave[1:]

        def den(w):
            return (
                1j * w * J0
                + (1 - np.exp(-1j * w * t[0])) * (J[0] - J0) / t[0]
                + np.exp(-1j * w * t[-1]) / eta
                + sum(
                    [
                        (J[k] - J[k - 1])
                        / (t[k] - t[k - 1])
                        * (np.exp(-1j * w * t[k - 1]) - np.exp(-1j * w * t[k]))
                        for k in range(1, NT - 1)
                    ]
                )
            )

        def Gstar(w):
            return 1j * w / den(w)

        for omega in omegas:
            G_star = Gstar(omega)
            g_star.append(G_star)
        return np.array(g_star)

    g_star = get_GstarMSD(new_times, J)
    return omegas, g_star


def _msd_to_g_star_mason(
    times: npt.NDArray[float], msd: npt.NDArray[float], radius: float, **kwargs
) -> (npt.NDArray[float], npt.NDArray[complex]):
    """
    Extract G* from MSD using Mason's method

    1. Mason, T. G. Estimating the viscoelastic moduli of complex fluids using the generalized Stokes–Einstein equation. Rheol. Acta 39, 371–378 (2000).

    """

    # remove entries where time <= 0
    # Mason's method does 1/t and negative
    # frequencies are un-physical
    msd = msd[np.where(times > 0)]
    times = times[times > 0]

    omegas = 1 / times
    log_times = np.log(times)
    log_msd = np.log(msd)

    def gamma(alpha):  # from [1]
        return 0.457 * np.power((1 + alpha), 2) - 1.36 * (1 + alpha) + 1.9

    # TO-DO: Possibly allow tuning of dxdt parameters? Currently chosen to match previous
    # hand-rolled derivative calculation
    alphas = dxdt(
        log_msd, log_times, kind="savitzky_golay", left=0.5, right=0.5, order=2
    )

    g_elastic = (
        0.0042 * np.cos(np.pi * alphas / 2) / (np.pi * radius * msd * gamma(alphas))
    )
    g_viscous = (
        0.0042 * np.sin(np.pi * alphas / 2) / (np.pi * radius * msd * gamma(alphas))
    )
    g_star = g_elastic + 1j * g_viscous

    return omegas, g_star
