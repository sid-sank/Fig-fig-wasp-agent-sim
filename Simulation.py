"""

"""
import numpy as np
import pandas as pd
import config
import setup 

# TODO: change function (distribution) of time generation
# TODO: check continuity correction on round function
# TODO: sometimes the functions can inherently generate a t=0 which is problematic
def update_state(phases, times, fruits, phase_params = config.phase_params, fruit_params = config.fruit_params):
	times[:] = times - 1
	phases[times <= 0] += 1
	phases[phases >= 6] = 0 
	new_times = np.zeros(np.sum(times <= 0))
	changing_phases = phases[times <= 0]
	for phase, params in enumerate(phase_params):
		n = np.sum(changing_phases == phase) 
		phase_times = np.round(np.random.normal(loc = params[0], scale = params[1], size = n))
		phase_times = np.maximum(phase_times, 1)
		new_times[changing_phases == phase] = phase_times
		if phase == 0:
			new_fruits = np.round(np.random.normal(loc = fruit_params[0], scale = fruit_params[1], size = n))
			new_fruit_trees = (times <= 0) & (phases == 0)
			fruits[new_fruit_trees] = new_fruits
	times[times <= 0] = new_times	
	return phases, times, fruits

#TODO: Implement power law dist for distances
#TODO: Test this against hand computed results for 3-4 4x5 situations and test for edge cases
def detect_collisions(tree_index, receptive_trees, wasps, times, tree_distances_mat = setup.distances, min_angles_mat = setup.min_angles, max_angles_mat = setup.max_angles, rollovers_mat = setup.rollovers,  r = config.r):
	N_wasps = int(wasps[tree_index] // times[tree_index])
	tree_distances = tree_distances_mat[tree_index]
	min_angles = min_angles_mat[tree_index]
	max_angles = max_angles_mat[tree_index]
	rollovers = rollovers_mat[tree_index]
	angles = np.random.uniform(0, 360, N_wasps)
	angles = np.array([0, 90, 180, 270])
	distances = np.array([1, 1, 1, 1]) 
	collisions = distances[None, :] >= tree_distances[:, None] - r
	collisions &= angles[None, :] <= max_angles[:, None]
	collisions &= angles[None, :] >= min_angles[:, None]
	collisions ^= rollovers[:, None]
	collisions &= receptive_trees[:, None]
	collisions_per_wasp = np.sum(collisions, axis = 0)
	multiple_collisions = collisions_per_wasp > 1
	if np.any(multiple_collisions):
		x = collisions[:, multiple_collisions]
		potential_trees = np.where(x, tree_distances[:, None], np.inf)
		closest_trees = np.argmin(potential_trees, axis = 0)
		resolved = np.zeros_like(x)
		resolved[closest_trees, np.arange(x.shape[1])] = True
		collisions[:, multiple_collisions] = resolved
	new_wasps = np.sum(collisions, axis = 1)
	wasps[tree_index] -= N_wasps
	wasps += new_wasps
	return wasps


# Code execution

# Setup

# Biological information
trees = config.trees
N = trees.shape[1]

# Data collection
columns = ["Iteration"] + ["day_" + str(x) for x in range(config.days + 1)]
output_data = pd.DataFrame(index = range(config.days + 1), columns = columns)
output_data.to_csv(output_file_name, index = False)

# Main loop
for i in range(config.iterations):
	phases, times, fruits = setup.tree_states_init(N)
	wasps = setup.wasps_init(phases)
	population_size = np.zeros(config.days + 1)
	population_size[0] = np.sum(wasps)
	for day in range(config.days):
		source_trees = phases == 4
		receptive_trees = phases ==2
		for ind, t in enumerate(source_trees):
			if not t:
				continue
			wasps = detect_collisions(ind, receptive_trees, wasps, times)
		phases, times, fruits = update_state(phases, times, fruits)
		#TODO is this line necessary
		wasps[np.isin(phases, {0, 1, 5})] = 0
		population_size[day + 1] = np.sum(wasps)
	row_df = pd.DataFrame(population_size[None])
	row_df.to_csv(output_file_name, mode = "a", index = False)


#TODO: include carrying capacity of wasps and reproduction term