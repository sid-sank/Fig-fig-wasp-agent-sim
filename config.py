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
r = 2

# Time for running each iteration
years = 0.5
days = round(years * 365)

# Number of iterations
iterations = 1