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

#Todo see if transposing the matrix would speed up your code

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


def tree_state_time_init(state, lengths):


	


def tree_states_init(n):
	states =  np.random.randint(0, 6, size = n)
	return states


# Constants to be defined



trees = tree_grid(space_size, 99)

distances = distance_matrix(trees)
angles = angle_matrix(trees)

#Maybe track where the minor arc overlaps +/- 180

