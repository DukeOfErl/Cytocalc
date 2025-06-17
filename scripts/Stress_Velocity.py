#! /usr/bin/env python3
# Usage: ./script.py <data-filename>

import os
import sys
import matplotlib.pyplot as plt
import numpy as np
import time
# from scipy.optimize import curve_fit
# import math

sys.path.append(os.path.join(os.path.dirname(__file__),"../src"))
from csmparser import CSMParser

filename = sys.argv[1]
parser = CSMParser()
sim = parser.parse_simFile(filename)

############################## Parameters #############################

n_frames = 1001
Lx = 2.80
Ly = 2.80
Lz = 2.80
freq = 1.0
max_strain = 0.28
dt = 0.001
interval = 0.001

#######################################################################

fig,ax = plt.subplots(figsize = (8,6))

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

frame_data = np.empty((n_frames,len(sim.frames[0].data),8))

fluc = []

disp = []

for i in range(n_frames):
    frame_data[i] = sim.frames[i].data

    posX = np.empty(len(sim.frames[0].data))
    posY = np.empty(len(sim.frames[0].data))
    posZ = np.empty(len(sim.frames[0].data))

    forceX = np.empty(len(sim.frames[0].data))
    forceY = np.empty(len(sim.frames[0].data))
    forceZ = np.empty(len(sim.frames[0].data))

    for j in range(len(sim.frames[0].data)):
        posX[j] = frame_data[i][j][1]
        posY[j] = frame_data[i][j][2]
        posZ[j] = frame_data[i][j][3]

for i in range(n_frames-1):

    for j in range(len(sim.frames[0].data)):

        forceX[j] = (frame_data[i+1][j][1]-frame_data[i][j][1])
        forceY[j] = (frame_data[i+1][j][2]-frame_data[i][j][2])#*0.001**2
        forceZ[j] = (frame_data[i+1][j][3]-frame_data[i][j][3])#*0.001**2

        ######################## Subtract contribution due to flow ########################

        forceX[j] = forceX[j] - (0.1*2*np.pi*freq*np.sin(2*np.pi*freq*i*0.001)*(posZ[j])*(0.001))

        ###################################################################################

        forceX[j] = forceX[j]/0.001
        forceY[j] = forceY[j]/0.001
        forceZ[j] = forceZ[j]/0.001


        disp.append(forceX[j])

        sxx[i] += posX[j]*forceX[j]
        sxy[i] += posX[j]*forceY[j]
        sxz[i] += posX[j]*forceZ[j]

        syx[i] += posY[j]*forceX[j]
        syy[i] += posY[j]*forceY[j]
        syz[i] += posY[j]*forceZ[j]

        szx[i] += posZ[j]*forceX[j]
        szy[i] += posZ[j]*forceY[j]
        szz[i] += posZ[j]*forceZ[j]

sxx = sxx/V
sxy = sxy/V
sxz = sxz/V
syx = syx/V
syy = syy/V
syz = syz/V
szx = szx/V
szy = szy/V
szz = szz/V

std = np.std(disp)
avg = np.mean(disp)

# label = ('Mean = {0:2.3f}; Std = {1:2.3f}'.format(avg,std))

# plt.hist(disp, bins = 50, density=True, stacked = True, label = label)

# end_time = time.time()

# print('The time taken is:', end_time-start_time, 'secs')



t = np.linspace(0,n_frames,n_frames)

# print(t)

# def fitfunc(x,a,f,b):
#     return a*np.sin(2*np.pi*f*x) + b*np.cos(2*np.pi*f*x)

# popt, curv = curve_fit(fitfunc,t,szx)

# print(popt)

# plt.plot(t,fitfunc(t,*popt),label = 'Fit')

# print(sxx)
# plt.plot(t,sxx,'--o', label = 'Sxx')
# plt.plot(t,sxy,'--o', label = 'Sxy')
# plt.plot(sxz,szx,'--o')
plt.plot(t,sxz,'--o', label = 'Sxz')
# plt.plot(t,syx,'--o', label = 'Syx')
# plt.plot(t,syy,'--o', label = 'Syy')
# plt.plot(t,syz,'--o', label = 'Syz')
plt.plot(t,szx,'--o', label = 'Szx')
# plt.plot(t,szy,'--o', label = 'Szy')
# plt.plot(t,szz,'--o', label = 'Szz')
# plt.plot(t,0.1*np.sin(2*np.pi*t), '--o',label = 'Strain')
# plt.xlim(-0.2,0.2)
# plt.ylim(0,9)

# def strain(x,a,freq):
    # return a*np.sin(2*np.pi*freq*x)

# plt.plot(t,strain(t,0.1,10),'--o')

# print(szx)

plt.xlabel('Time', size = 20, fontweight = 'bold')
plt.ylabel('Stress', size = 20, fontweight = 'bold')

plt.legend(prop = {'size':15})
plt.grid()
# plt.savefig('Stress_Vel_f1_xy.png')
plt.show()
    




