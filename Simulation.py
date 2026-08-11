"""

"""
import numpy as np
import pandas as pd
import config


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
	a_1 = np.reshape(trees, (2, trees.shape[1], 1))
	a_2 = np.reshape(trees, (2, 1, trees.shape[1]))
	mat = a_2 - a_1
	mat = np.degrees(np.arctan2(mat[1], mat[0]))
	mat[mat < 0] += 360
	return(mat)

def angle_limits(dist, ang, r = config.r):
	offset = np.degrees(np.arcsin(r / dist))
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
	max_mat_corrected = np.where(rollover_mat, min_mat, max_mat)
	proximity_mask = dist < r 
	max_mat_corrected[proximity_mask] = 360
	min_mat_corrected[proximity_mask] = 0
	return min_mat_corrected, max_mat_corrected, rollover_mat

# TODO: change function (distribution) of time generation
# TODO: check continuity correction on round function
# TODO: sometimes the functions can inherently generate a t=0 which is problematic
def update_state(phases, times, fruits, phase_params = config.phase_params, fruit_params = config.fruit_params):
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

def tree_states_init(n, phase_params = config.phase_params, fruit_params = config.fruit_params):
	probabilities = [x[0] for x in phase_params]
	probabilities = np.array(probabilities)
	probabilities = probabilities/ np.sum(probabilities)
	phases =  np.random.choice(range(0,6), size = n, p = probabilities)
	times = np.zeros(n)
	fruits = np.round(np.random.normal(loc = fruit_params[0], scale = fruit_params[1], size = n))
	for phase, params in enumerate(phase_params):
		n = np.sum(phases == phase)
		times[phases == phase] = np.round(np.random.uniform(0, params[0], n))
	return phases, times, fruits

def wasps_init(phases, wasp_params = config.wasp_params):
	wasps = np.zeros(phases.shape[0])
	populated_trees = np.isin(phases, [2, 3, 4])
	wasps[populated_trees] = np.round(np.random.normal(loc = wasp_params[0], scale = wasp_params[1], size = np.sum(populated_trees)))
	return wasps

#TODO: Implement power law dist for distances
#TODO: Test this against hand computed results for 3-4 4x5 situations and test for edge cases
#TODO: Would a 3d broadcasting make this quicker
def detetct_collisions(N_wasps, tree_distances, min_angles, max_angles, rollovers, in_phase_trees, r = config.r):
	angles = np.random.uniform(0, 360, N_wasps)
	angles = np.array([0, 90, 180, 270])
	distances = np.array([1, 1, 1, 1]) 
	within_dist = distances[None, :] >= tree_distances[:, None] - r
	within_upper_angle = angles[None, :] <= max_angles[:, None]
	within_lower_angle = angles[None, :] >= min_angles[:, None]
	#TODO: Combine all operations to avoid using memory for intermediate stages
	within_angle = within_lower_angle & within_upper_angle
	within_angle = within_angle ^ rollovers[:, None]
	collisions = within_angle & within_dist
	collisions = collisions & in_phase_trees[:, None]
	collisions_per_wasp = np.sum(collisions, axis = 0)
	multiple_collisions = collisions_per_wasp > 1
	if np.any(multiple_collisions):
		#TODO: is there a more efficient way to do this with broadcasting
		x = collisions[:, multiple_collisions]
		closest_trees = np.where(x, tree_distances[:, None], np.inf)
		print(np.min(closest_trees, axis = 0))
		closest_trees = np.where(closest_trees == np.min(closest_trees, axis = 0), True, False)
		collisions[:, multiple_collisions] = closest_trees
		# collisions = np.where(collisions_per_wasp > 1, np.where(collisions = argmin(collisions), ), collisions)
	new_wasps = np.sum(collisions, axis = 1)
	print(tree_distances, "\n", min_angles, "\n", max_angles, "\n", within_dist, "\n", within_angle, "\n", collisions)
	print(new_wasps)
	return(new_wasps)

# List of tree coordinates
trees = tree_grid(config.space_size, config.spacing)
trees = np.array([[1,2,3,4,5],[1.4,1.3,1.2,1.1,1]])


# Code execution

# Setup
# Spatial information
distances = distance_matrix(trees)
angles = angle_matrix(trees)
min_angles, max_angles, rollovers = angle_limits(distances, angles, 2)
del angles

# Biological information
phases, times, fruits = tree_states_init(5)
wasps = wasps_init(phases)


# Main loop
for i in range(config.iterations):
	for j in range(config.days):
		for k in range(trees.shape[1]):
			x = detetct_collisions(wasps[k], distances[k], min_angles[k], max_angles[k], rollovers[k])


in_phase_trees = phases == 2
detetct_collisions(4, distances[0], min_angles[0], max_angles[0], rollovers[0], in_phase_trees)

