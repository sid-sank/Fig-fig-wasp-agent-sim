import os
import numpy as np
import pandas as pd
import config_parser
from concurrent.futures import ProcessPoolExecutor, as_completed

from setup import setup
from Simulation import simulate

if __name__ == "__main__":
	root = os.path.dirname(__file__)
	os.makedirs(os.path.join(root, "results"), exist_ok = True)
	for path in os.listdir(os.path.join(root, "configs")):
		if path == "config_template.yaml" or not path.endswith(".yaml"):
			continue
		print(f'Scenario: {path}')
		config = config_parser.load_config(os.path.join(root, "configs", path))
		su = setup(config)
		iterations = config.iterations
		output_path = os.path.join(root, "results", os.path.splitext(path)[0])
		output_data = pd.DataFrame(columns = ["Iteration", "Day", "Population_size"])
		output_data.to_csv(f"{output_path}_{config.output_file_name}", index = False)
		with ProcessPoolExecutor(max_workers= max(1, os.cpu_count() - 2)) as ex:
			futures = [ex.submit(simulate, config, su, i) for i in range(iterations)]
			for f in as_completed(futures):
				population_size, i = f.result()
				row_df = pd.DataFrame({"Iteration": np.full((config.days + 1), (i + 1)),
										"Day": np.arange(config.days + 1),
										"Population_size": population_size})
				row_df.to_csv(f"{output_path}_{config.output_file_name}", mode = "a", index = False, header = False)
				print(f"Iteration {i + 1} complete")
		

 
