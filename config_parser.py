import numpy as np
import yaml
from dataclasses import dataclass, field

@dataclass
class config_raw:
	a: int
	b: int
	c: int
	d: int
	e: int
	f: int
	fruit_params: list
	syconium_galls: int
	wasp_params: list
	wasp_fecundity: int
	dispersal_distance_mean: int
	dispersal_distance_sd: int
	r: int
	years: int
	iterations: int
	output_file_name: str
	grid: bool
	space_size: Optional[list] = None
	spacing: Optional[list] = None
	X: Optional[list] = None
	Y: Optional[list] = None

@dataclass
class config:
	phase_params: list
	fruit_params: tuple
	syconium_galls: int
	wasp_params: tuple
	wasp_fecundity: int
	dispersal_params: tuple
	trees: np.ndarray
	r: int
	days: int
	iterations: int
	output_file_name: str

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

def load_config(path):
	with open(path) as file:
		data = yaml.safe_load(file)
	raw_data = config_raw(**data)
	if raw_data.grid:
		trees = tree_grid(raw_data.space_size, raw_data.spacing)
	else:
		trees = np.vstack((raw_data.X, raw_data.Y))
	parsed_data = config(
		phase_params = [raw_data.f, raw_data.a, raw_data.b, raw_data.c, raw_data.d, raw_data.e],
		fruit_params = tuple(raw_data.fruit_params),
		syconium_galls = raw_data.syconium_galls,
		wasp_params = tuple(raw_data.wasp_params),
		wasp_fecundity = raw_data.wasp_fecundity,
		dispersal_params = (raw_data.dispersal_distance_mean, raw_data.dispersal_distance_sd),
		trees = trees,
		r = raw_data.r,
		days = int(raw_data.years * 365),
		iterations = raw_data.iterations,
		output_file_name = f"{raw_data.output_file_name}.csv"
		)
	del raw_data
	return parsed_data
