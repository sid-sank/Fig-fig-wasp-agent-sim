import numpy as np
from dataclasses import dataclass

@dataclass
class data:
	distances: np.ndarray
	min_angles: np.ndarray
	max_angles: np.ndarray
	rollovers: np.ndarray
	N: int

def setup(config):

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

	# Code execution

	# Setup
	trees = config.trees
	distances = distance_matrix(trees)
	angles = angle_matrix(trees)
	min_angles, max_angles, rollovers = angle_limits(distances, angles, 2)
	del angles

	output = data(
		distances = distances,
		min_angles = min_angles,
		max_angles = max_angles,
		rollovers = rollovers,
		N = trees.shape[1]
		)
	return output
