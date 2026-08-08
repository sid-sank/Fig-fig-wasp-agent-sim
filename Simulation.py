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

#TODO: add exception for the case where trees are very close
def distance_matrix(trees):
	a_1 = np.reshape(trees, (2, trees.shape[1], 1))
	a_2 = np.reshape(trees, (2, 1, trees.shape[1]))
	mat = a_2 - a_1
	mat = np.sqrt(np.sum(mat ** 2, axis = 0))
	return mat

def angle_matrix(trees):
	a_1 = np.reshape(trees, (2, trees.shape[1], 1))
	a_2 = np.reshape(trees, (2, 1, trees.shape[1]))
	mat = a_2 - a_1
	mat = np.degrees(np.arctan2(mat[1], mat[0]))
	mat[mat < 0] += 360
	return(mat)

# TODO: Figure out angle corrections (peridodicity + area of overlap)
def angle_limits(dist, ang, r):
	offset = np.degrees(np.arcsin(np.clip(r / dist, -1, 1)))
	min_mat = ang - offset
	max_mat = ang + offset
	min_mat = np.where(np.isclose(min_mat, 0, atol = 1e-9), 0, min_mat)
	max_mat = np.where(np.isclose(min_mat, 360, atol = 1e-9), 360, max_mat)
	greater_mask = max_mat > 360
	lesser_mask = min_mat < 0	
	max_mat[greater_mask] -= 360
	min_mat[lesser_mask] += 360
	rollover_mat = np.zeros(ang.shape, dtype = bool)
	rollover_mat[greater_mask | lesser_mask] = True
	min_mat_corrected = np.where(rollover_mat, max_mat, min_mat)
	max_mat_corrected = np.where(rollover_mat, min_mat, min_mat)
	proximity_mask = dist < r 
	max_mat_corrected[proximity_mask] = 360
	min_mat_corrected[proximity_mask] = 0
	return min_mat_corrected, max_mat_corrected, rollover_mat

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
def detetct_collisions(N, tree_distances, max_angles, min_angles, rollovers):
	angles = np.random.uniform(0, 360, N)
	angles = np.array([0, 90, 180, 270])
	distances = np.array([1, 1, 1, 1]) 
	within_dist = distances[None, :] >= tree_distances[:, None]
	within_upper_angle = angles[None, :] <= max_angles[:, None]
	within_lower_angle = angles[None, :] >= min_angles[:, None]
	within_angle = within_lower_angle & within_upper_angle
	within_angle_corrected = within_angle ^ rollovers[:, None]
	print(tree_distances , "\n", within_dist, "\n", within_angle_corrected)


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

trees = np.array([[1,2,3,4,5],[1.4,1.3,1.2,1.1,1]])


# Code execution

distances = distance_matrix(trees)
angles = angle_matrix(trees)
print(angles)
min_angles, max_angles, rollovers = angle_limits(distances, angles, 2)
# print(min_angles,"\n", max_angles, "\n", rollovers)
phases, times, fruits = tree_states_init(5, phase_params, fruit_params)
wasps = wasps_init(phases)

detetct_collisions(5, distances[0], min_angles[0], max_angles[0], rollovers[0])


# TODO: Maybe track where the minor arc overlaps +/- 180

