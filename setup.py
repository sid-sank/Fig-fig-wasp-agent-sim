import numpy as np
import config

# Returns a NxN matrix of pairwise distances (i -> j) for all trees
def distance_matrix(trees):
	a_1 = np.reshape(trees, (2, trees.shape[1], 1))
	a_2 = np.reshape(trees, (2, 1, trees.shape[1]))
	mat = a_2 - a_1
	mat = np.sqrt(np.sum(mat ** 2, axis = 0))
	return mat

# Returns an NxN matrix of pairwise angles (j <- i -> [inf, y_i]) for all trees (is not symmetrical)
def angle_matrix(trees):
	a_1 = np.reshape(trees, (2, trees.shape[1], 1))
	a_2 = np.reshape(trees, (2, 1, trees.shape[1]))
	mat = a_2 - a_1
	mat = np.degrees(np.arctan2(mat[1], mat[0]))
	mat[mat < 0] += 360
	return mat

def angle_limits(dist, ang, r = config.r):
	offset = np.degrees(np.arcsin(r / dist))
	min_mat = ang - offset
	max_mat = ang + offset
	min_mat = np.where(np.isclose(min_mat, 0, atol = 1e-9), 0, min_mat)
	max_mat = np.where(np.isclose(max_mat, 360, atol = 1e-9), 360, max_mat)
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

def tree_states_init(n, phase_params = config.phase_params, fruit_params = config.fruit_params):
	probabilities = [x[0] for x in phase_params]
	probabilities = np.array(probabilities)
	probabilities = probabilities/ np.sum(probabilities)
	phases =  np.random.choice(range(0,6), size = n, p = probabilities)
	times = np.zeros(n)
	fruits = np.round(np.random.normal(loc = fruit_params[0], scale = fruit_params[1], size = n))
	for phase, params in enumerate(phase_params):
		n_in_phase = np.sum(phases == phase)
		times[phases == phase] = np.round(np.random.uniform(1, params[0], n_in_phase))
	times = np.maximum(times, 1)
	return phases, times, fruits

def wasps_init(phases, wasp_params = config.wasp_params):
	wasps = np.zeros(phases.shape[0])
	populated_trees = np.isin(phases, [2, 3, 4])
	wasps[populated_trees] = np.round(np.random.normal(loc = wasp_params[0], scale = wasp_params[1], size = np.sum(populated_trees)))
	return wasps

# Code execution

# Setup
# Spatial information
trees = config.trees
distances = distance_matrix(trees)
angles = angle_matrix(trees)
min_angles, max_angles, rollovers = angle_limits(distances, angles, 2)
del angles

# Biological information
phases, times, fruits = tree_states_init(config.trees.shape[1])
wasps = wasps_init(phases)
tree_info = (phases, times, fruits)