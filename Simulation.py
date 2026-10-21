"""

"""
import numpy as np
import pandas as pd
import os


# TODO: check continuity correction on round function
def update_state(phases, times, fruits, config):
	phase_params = config.phase_params
	fruit_params = config.fruit_params
	times[:] = times - 1
	phases[times <= 0] += 1
	phases[phases >= 6] = 0 
	new_times = np.zeros(np.sum(times <= 0))
	changing_phases = phases[times <= 0]
	for phase, params in enumerate(phase_params):
		n = np.sum(changing_phases == phase) 
		phase_times = np.round(np.random.poisson(params, size = n))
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
def detect_collisions(tree_index, receptive_trees, wasps, times, setup, config):
	r = config.r
	dispersal_params = config.dispersal_params
	N_wasps = int(wasps[tree_index] // times[tree_index])
	tree_distances = setup.distances[tree_index]
	min_angles = setup.min_angles[tree_index]
	max_angles = setup.max_angles[tree_index]
	rollovers = setup.rollovers[tree_index]
	angles = np.random.uniform(0, 360, N_wasps)
	dispersal_mean = dispersal_params[0]
	dispersal_sd = dispersal_params[1]
	dispersal_distances = np.random.normal(loc = dispersal_mean, scale = dispersal_sd, size = N_wasps)
	dispersal_distances = np.maximum(dispersal_distances, 0)
	collisions = dispersal_distances[None, :] >= (tree_distances[:, None] - r)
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
	return new_wasps

def tree_states_init(setup, config):
	n = setup.N
	phase_params = config.phase_params
	fruit_params = config.fruit_params
	probabilities = [x for x in phase_params]
	probabilities = np.array(probabilities)
	probabilities = probabilities/ np.sum(probabilities)
	phases =  np.random.choice(range(0,6), size = n, p = probabilities)
	times = np.zeros(n)
	fruits = np.round(np.random.normal(loc = fruit_params[0], scale = fruit_params[1], size = n))
	for phase, params in enumerate(phase_params):
		n_in_phase = np.sum(phases == phase)
		times[phases == phase] = np.round(np.random.uniform(1, params, n_in_phase))
	times = np.maximum(times, 1)
	return phases, times, fruits

def wasps_init(phases, config):
	wasp_params = config.wasp_params
	wasps = np.zeros(phases.shape[0])
	populated_trees = np.isin(phases, [2, 3, 4])
	wasps[populated_trees] = np.round(np.random.normal(loc = wasp_params[0], scale = wasp_params[1], size = np.sum(populated_trees)))
	return wasps

# Code execution
def simulate(config, setup, path):

	# Setup
	# Data collection
	output_data = pd.DataFrame(columns = ["Iteration", "Day", "Population_size", "receptive_trees"])
	output_data.to_csv(f"{path}_{config.output_file_name}", index = False)

	# Main loop
	for i in range(config.iterations):
		phases, times, fruits = tree_states_init(setup, config)
		wasps = wasps_init(phases, config)
		population_size = np.zeros(config.days + 1)
		population_size[0] = np.sum(wasps)
		pop_receptive_tree = np.zeros(config.days + 1)
		pop_receptive_tree[0] = np.sum(phases == 2)
		for day in range(config.days):
			source_trees = phases == 4
			receptive_trees = phases ==2
			new_wasps = np.zeros_like(wasps)
			for ind, t in enumerate(source_trees):
				if not t:
					continue
				new_wasps += detect_collisions(ind, receptive_trees, wasps, times, setup, config)
			wasps += new_wasps * config.wasp_fecundity
			wasps += new_wasps * config.wasp_fecundity * (1 - (wasps / (fruits * config.syconium_galls)))
			wasps =  np.maximum(wasps, 0)
			phases, times, fruits = update_state(phases, times, fruits, config)
			population_size[day + 1] = np.sum(wasps)
			pop_receptive_tree[day + 1] = np.sum(receptive_trees)
			if day % 356 == 0:
				print(f"Iteration: {i}; year: {day//365}")
		row_df = pd.DataFrame({"Iteration": np.full((config.days + 1), (i + 1)),
								"Day": np.arange(config.days + 1),
								"Population_size": population_size,
								"receptive_trees": pop_receptive_tree})
		row_df.to_csv(f"{path}_{config.output_file_name}", mode = "a", index = False, header = False)


	#TODO: include carrying capacity of wasps and reproduction term
	#TODO: remove syconia for trees not in phase
	#TODO: remove wasps in phase 4 from wasps_init
	#TODO: try seeding a few source trees rather than all trees at day 0