# Cytocalc: An Open-Source Analysis Tool for Cytosim Simulations of the Cytoskeleton
## Göttingen Univeristy, Renewing Active Matter group, 2024

Cytocalc is an open-source code suite for parsing and analyzing outputs from the Cytosim© simulation package (itself developed by François Nédélec, see cytosim.org).
Cytocalc can be used for both biological oriented and soft-matter physics oriented research questions. Initial analysis functionality is offered, such as  for the measurement of an actomyosin contraction rate and of viscoelasticity via the complex shear modulus.

In addition to analysis functions implemented fully by the Cytocalc deveoplers, Cytocalc also offers some functions from the Freud package (https://github.com/glotzerlab/freud) or functions that call on Freud to then produce higher level functionality.

<div style="text-align: center;">
  <img src="/docs/figures/MSD_and_G_vs_w.png" alt="Example measurement of MSD and Complex shear modulus in a cross-linked actin network" width="600" />
  <p><em>Figure 1: Example Cytocalc measurement of Mean Square Displacement vs time and Complex shear modulus (G' storage and G'' loss moduli) in a cross-linked actin network simulated in Cytosim</em></p>
</div>

### Getting Started

The [Cytocalc documentation](https://vadakkeputha.pages.gwdg.de/csmparser) provides detailed instructions on installing and using Cytocalc.

Operating systems: The code has been written (and tested to work) on Fedora 39. The following steps in setting up the code should work in most UNIX-based systems. It should also be easy to port this to Windows, but the code has not been tested there.

### For Developers

Check out the Developers guide in the [Cytocalc documentation](https://vadakkeputha.pages.gwdg.de/csmparser)

To contact the developers email Yoav G. Pollack at yoavpol@gmail.com

## Acknowledgements
We acknowledge support by the Deutsche Forschungsgemeinschaft (DFG, German Research Foundation) – Project-ID 449750155 – RTG 2756, project A3
