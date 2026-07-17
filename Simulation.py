"""

"""

import numpy as np
import pandas as pd


# Define a space size (resolution in m)
space_size = (10000, 10000) # 1km^2

# Define a matrix of tree positions
def tree_grid(space, dist):
	x, y = space
	x_arr = np.linspace(0, x, x//dist)
	y_arr = np.linspace(0, y, y//dist)
	X, Y = np.meshgrid(x_arr, y_arr)
	X = X.flatten()
	Y = Y.flatten()
	grid = np.vstack((X, Y))
	return(grid)

# TODO: see if transposing the matrix would speed up your code

def distance_matrix(trees):
	N = trees.shape[1]
	mat = np.zeros((N,N))
	for i in range(N):
		diff = trees - np.reshape(trees[:, i], (2,1))
		dist = np.sqrt(np.sum(diff ** 2, axis = 0))
		mat[i] = dist
	return(mat + np.identity(N))

def angle_matrix(trees):
	N = trees.shape[1]
	mat = np.zeros((N,N))
	for i in range(N):
		diff = trees - np.reshape(trees[:, i], (2,1))
		angle = np.degrees(np.arctan2(diff[1], diff[0]))
		mat[i] = angle
	return(mat)

# TODO: Figure out angle corrections (peridodicity + area of overlap)
def angle_limits(dist, ang, r):
	offset = np.degrees(np.arcsin(r / dist))
	min_mat = ang - offset
	# min_mat[min_mat <]
	max_mat = ang + offset
	return min_mat, max_mat

"""
Fig phenophase codes

1 - a) pre-receptive phase where synconia are developing
2 - b) receptive phase where pollinators can enter the tree
3 - c) post pollination/ developmentas phase where wasp eggs develop
4 - d) emergence phase where wasps begin dispersal
5 - e) fruit ripening phase where fruits develop seeds
0 - f) gap phase where there are no synconia

"""

# TODO: change function of time generation
# TODO: check continuity correction on round function
# TODO: sometimes the functions can inherently generate a t=0 which is problematic
def update_state(phases, times, phase_params):
	times = times - 1
	new_times = np.zeros(np.sum(times <= 0))
	changing_phases = phases[times <= 0]
	for phase, params in enumerate(phase_params):
		n = np.sum(changing_phases == phase) 
		phase_times = np.round(np.random.normal(loc = params[0], scale = params[1], size = n))
		new_times[changing_phases == phase] = phase_times
	phases[times <= 0] += 1
	phases[phases >= 7] = 0 
	times[times <= 0] = new_times	
	return phases, times

def tree_states_init(n, phase_params):
	phases =  np.random.randint(0, 6, size = n)
	times = np.zeros(n)
	s, times = update_state(phases, times, phase_params)
	return phases, times



# Constants to be defined

# List of tree coordinates
trees = tree_grid(space_size, 99)

# Fig phenophases and their lengths
"""
Fig phenophase codes

format represents:
value stored in model  - phase code and variable phase lenght is assigned to) phase description

1 - a) pre-receptive phase where synconia are developing
2 - b) receptive phase where pollinators can enter the tree
3 - c) post pollination/ developmentas phase where wasp eggs develop
4 - d) emergence phase where wasps begin dispersal
5 - e) fruit ripening phase where fruits develop seeds
0 - f) gap phase where there are no synconia
"""
a = (10, 3)
b = (3, 1)
c = (14, 2)
d = (2, 1)
e = (15, 3)
f = (40, 5)

phase_params = [f, a, b, c, d, e]


# Code execution

distances = distance_matrix(trees)
angles = angle_matrix(trees)
phases, times = tree_states_init(10, phase_params)
for i in range(5):
	phases, times = update_state(phases, times, phase_params)
	


# TODO: Maybe track where the minor arc overlaps +/- 180

