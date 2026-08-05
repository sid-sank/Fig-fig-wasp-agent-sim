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

def distance_matrix(trees):
	a_1 = np.reshape(trees, (2, trees.shape[1], 1))
	a_2 = np.reshape(trees, (2, 1, trees.shape[1]))
	mat = a_2 - a_1
	mat = np.sqrt(np.sum(mat ** 2, axis = 0))
	return mat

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
3 - c) post pollination/ development phase where wasp eggs develop
4 - d) emergence phase where wasps begin dispersal
5 - e) fruit ripening phase where fruits develop seeds
0 - f) gap phase where there are no synconia

"""

# TODO: change function (distribution) of time generation
# TODO: check continuity correction on round function
# TODO: sometimes the functions can inherently generate a t=0 which is problematic
def update_state(phases, times, phase_params, fruits, fruit_params):
	times = times - 1
	phases[times <= 0] += 1
	phases[phases >= 6] = 0 
	new_times = np.zeros(np.sum(times <= 0))
	changing_phases = phases[times <= 0]
	for phase, params in enumerate(phase_params):
		n = np.sum(changing_phases == phase) 
		phase_times = np.round(np.random.normal(loc = params[0], scale = params[1], size = n))
		new_times[changing_phases == phase] = phase_times
		if phase == 0:
			new_fruits = np.round(np.random.normal(loc = fruit_params[0], scale = fruit_params[1], size = n))
			new_fruit_trees = (times <= 0) & (phases == 0)
			fruits[new_fruit_trees] = new_fruits
	times[times <= 0] = new_times	
	return phases, times, fruits

#TODO: all trees will not change phenophase at the same time initially, figure out how to make this more representative
def tree_states_init(n, phase_params, fruit_params):
	phases =  np.random.randint(0, 6, size = n)
	times = np.zeros(n)
	fruits = np.round(np.random.normal(loc = fruit_params[0], scale = fruit_params[1], size = n))
	for phase, params in enumerate(phase_params):
		n = np.sum(phases == phase)
		times[phases == phase] = np.round(np.random.uniform(0, params[0], n))
	return phases, times, fruits

def wasps_init(phases):
	wasps = np.zeros(phases.shape[0])
	populated_trees = np.isin(phases, [2, 3, 4])
	wasps[populated_trees] = np.round(np.random.normal(loc = 100, scale = 10, size = np.sum(populated_trees)))
	return wasps

#TODO: Implement power law dist for distances
def detetct_collisions(N, tree_distances):
	angles = np.random.uniform(0, 360, N)
	# distances = np.random.normal(200, 50, N)
	distances = np.array([0, 1, 2, 3]) * np.sqrt(2)
	within_dist = distances[None, :] <= tree_distances[:, None]
	print(within_dist)
	


# Constants to be defined

# List of tree coordinates
trees = tree_grid(space_size, 99)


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
d = (2, 1) #TODO: reduce sd
e = (15, 3)
f = (40, 5)

phase_params = [f, a, b, c, d, e]
fruit_params = (500, 50)

trees = np.array([[1,2,3,4,5],[1,2,3,4,5]])


# Code execution

distances = distance_matrix(trees)
angles = angle_matrix(trees)
phases, times, fruits = tree_states_init(5, phase_params, fruit_params)
wasps = wasps_init(phases)
print(phases, "\n", wasps, "\n", fruits)
for i in range(20):
	phases, times, fruits = update_state(phases, times, phase_params, fruits, fruit_params)
	print(phases, times, fruits)



# TODO: Maybe track where the minor arc overlaps +/- 180

