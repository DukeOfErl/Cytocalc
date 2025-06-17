#! /usr/bin/env python3
# Usage: ./script.py <data-filename>

# This uses Forces and Tensions output by Cytosim in report files to calculate the Virial Stress Tensor

import os
import sys
import matplotlib.pyplot as plt
import numpy as np
import time
from scipy.optimize import curve_fit

sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser


filename = sys.argv[1]
parser = CSMParser()
sim = parser.parse_simFile(filename)

############################## Parameters #############################

n_frames = 501
Lx = 2.80
Ly = 2.80
Lz = 2.80
freq = 1.0
max_strain = 0.28
dt = 0.001
interval = 0.1

#######################################################################

sxx = np.zeros(n_frames)
sxy = np.zeros(n_frames)
sxz = np.zeros(n_frames)
syx = np.zeros(n_frames)
syy = np.zeros(n_frames)
syz = np.zeros(n_frames)
szx = np.zeros(n_frames)
szy = np.zeros(n_frames)
szz = np.zeros(n_frames)

V = Lx*Ly*Lz

# start_time = time.time()

for i in range(n_frames):
    frame_data = sim.frames[i].data

    N = len(frame_data)  - 1

    r = np.zeros(N)

    tensionX = np.zeros(N)
    tensionY = np.zeros(N)
    tensionZ = np.zeros(N)

    posX = [float(k) for k in frame_data.posX]
    posY = [float(k) for k in frame_data.posY]
    posZ = [float(k) for k in frame_data.posZ]

# Wrapping the co-ordinates accounting for Periodic Boindary Conditions #####

    # for p in range(len(posX)):
    #     if abs(posX[p]) > Lx/2:
    #         posX[p] = posX[p] - Lx*(abs(posX[p])/posX[p])

    #     if abs(posY[p]) > Ly/2:
    #         posY[p] = posY[p] - Ly*(abs(posY[p])/posY[p])

    #     if abs(posZ[p]) > Lz/2:
    #         posZ[p] = posZ[p] - Lz*(abs(posZ[p])/posZ[p])       

########################################################################

    forceX = [float(k) for k in frame_data.forceX]
    forceY = [float(k) for k in frame_data.forceY]
    forceZ = [float(k) for k in frame_data.forceZ]

    tension = [float(k) for k in frame_data.tension]

    for j in range(N-1):

        r[j] = r[j] + np.sqrt((posX[j+1]-posX[j])**2 + (posY[j+1]-posY[j])**2+ (posZ[j+1]-posZ[j])**2)

        tensionX[j] = tensionX[j] + tension[j]*(posX[j+1]-posX[j])/r[j]
        tensionY[j] = tensionY[j] + tension[j]*(posY[j+1]-posY[j])/r[j]
        tensionZ[j] = tensionZ[j] + tension[j]*(posZ[j+1]-posZ[j])/r[j]

    for j in range(1,N-1):

        sxx[i] += (posX[j])*(forceX[j] + tensionX[j] - tensionX[j-1])
        sxy[i] += (posX[j])*(forceY[j] + tensionY[j] - tensionY[j-1])
        sxz[i] += (posX[j])*(forceZ[j] + tensionZ[j] - tensionZ[j-1])

        syx[i] += (posY[j])*(forceX[j] + tensionX[j] - tensionX[j-1])
        syy[i] += (posY[j])*(forceY[j] + tensionY[j] - tensionY[j-1])
        syz[i] += (posY[j])*(forceZ[j] + tensionZ[j] - tensionZ[j-1])

        szx[i] += (posZ[j])*(forceX[j] + tensionX[j] - tensionX[j-1])
        szy[i] += (posZ[j])*(forceY[j] + tensionY[j] - tensionY[j-1])
        szz[i] += (posZ[j])*(forceZ[j] + tensionZ[j] - tensionZ[j-1])

    sxx[i] += (posX[0])*(forceX[0] + tensionX[0]) + (posX[N])*(forceX[N] - tensionX[N-1])
    sxy[i] += (posX[0])*(forceY[0] + tensionY[0]) + (posX[N])*(forceY[N] - tensionY[N-1])
    sxz[i] += (posX[0])*(forceZ[0] + tensionZ[0]) + (posX[N])*(forceZ[N] - tensionZ[N-1])

    syx[i] += (posY[0])*(forceX[0] + tensionX[0]) + (posY[N])*(forceX[N] - tensionX[N-1]) 
    syy[i] += (posY[0])*(forceY[0] + tensionY[0]) + (posY[N])*(forceY[N] - tensionY[N-1])
    syz[i] += (posY[0])*(forceZ[0] + tensionZ[0]) + (posY[N])*(forceZ[N] - tensionZ[N-1])

    szx[i] += (posZ[0])*(forceX[0] + tensionX[0]) + (posZ[N])*(forceX[N] - tensionX[N-1])
    szy[i] += (posZ[0])*(forceY[0] + tensionY[0]) + (posZ[N])*(forceY[N] - tensionY[N-1])
    szz[i] += (posZ[0])*(forceZ[0] + tensionZ[0]) + (posZ[N])*(forceZ[N] - tensionZ[N-1])




sxx = -sxx/V
sxy = -sxy/V
sxz = -sxz/V
syx = -syx/V
syy = -syy/V
syz = -syz/V
szx = -szx/V
szy = -szy/V
szz = -szz/V


# end_time = time.time()

t = np.linspace(0,(n_frames-1)*interval,n_frames)

def fitfunc(x,a,b):
    return a*np.sin(2*np.pi*freq*x - b)

popt, curv = curve_fit(fitfunc,t,szx)

plt.plot(t,fitfunc(t,*popt),label = 'fit')

print("G' = {0:2.3f}, G'' = {1:2.3f}".format(popt[0]*np.cos(popt[1])/max_strain,popt[0]*np.sin(popt[1])/max_strain))

# plt.plot(t,sxx,'--o', label = 'Sxx')
# plt.plot(t,sxy,'--o', label = 'Sxy')
# plt.plot(t,sxz,'--o', label = 'Sxz')
# plt.plot(t,syx,'--o', label = 'Syx')
# plt.plot(t,syy,'--o', label = 'Syy')
# plt.plot(t,syz,'--o', label = 'Syz')
plt.plot(t,szx,'--o', label = 'Szx')
# plt.plot(t,szy,'--o', label = 'Szy')
# plt.plot(t,szz,'--o', label = 'Szz')
plt.plot(t,max_strain*np.sin(2*np.pi*freq*t), '--o',label = 'Strain',linewidth = 5)

plt.xlabel('Time')
plt.ylabel('Stress')
plt.legend()
plt.legend()
plt.show()
    




