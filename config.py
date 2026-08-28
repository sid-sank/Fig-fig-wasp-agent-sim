import numpy as np

"""
Fig phenophase codes

format represents:
value stored in model  - phase code and variable phase length is assigned to) phase description

1 - a) pre-receptive phase where synconia are developing
2 - b) receptive phase where pollinators can enter the tree
3 - c) post pollination/ developmental phase where wasp eggs develop
4 - d) emergence phase where wasps begin dispersal
5 - e) fruit ripening phase where fruits develop seeds
0 - f) gap phase where there are no synconia
"""

# Each tuple represents Mean and SD of the respective phase
a = (10, 3)
b = (3, 1)
c = (14, 2)
d = (2, 1) #TODO: reduce sd
e = (15, 3)
f = (40, 5)

# Define order or phenophases (do not change as order is integral to code function)
phase_params = [f, a, b, c, d, e]
# Mean and SD of number of synconia produced per tree on average
fruit_params = (500, 50)
# Mean and SD of number of wasps per trees in phases containing wasps per tree in appropriate phase on day 1
wasp_params = (100, 10)


# Define a space size (resolution in m)
space_size = (10000, 10000) # 1km^2
spacing = 99

# Define a matrix of tree positions for null model
def tree_grid(space, dist):
	x, y = space
	x_arr = np.linspace(0, x, x//dist)
	y_arr = np.linspace(0, y, y//dist)
	X, Y = np.meshgrid(x_arr, y_arr)
	X = X.flatten()
	Y = Y.flatten()
	grid = np.vstack((X, Y))
	return(grid)

# Tree coordinates for null model
trees = tree_grid(space_size, spacing)

# Alternately supply specific coordinates for a given scenario format ([[x1,x2, ...], [y1, y2, ...]])
trees = np.array([[1,2,3,4,5],[1.4,1.3,1.2,1.1,1]])

# Radius of "catchment zone" of tree in meters
r = 2

# Time for running each iteration
years = 0.5
days = round(years * 365)

# Number of iterations to run the simulation for
iterations = 5

output_file_name = "results"
output_file_name = output_file_name + ".csv"