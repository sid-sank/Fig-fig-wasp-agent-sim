import os
import config_parser
from setup import setup
from Simulation import simulate

root = os.path.dirname(__file__)

for path in os.listdir(os.path.join(root, "configs")):
	if os.path.isfile(path):
		continue
	if path == "config_template.yaml":
		continue
	config = config_parser.load_config(os.path.join(root, "configs", path))
	setup = setup(config)
	output_path = os.path.join(root, "results", path)
	simulate(config, setup, output_path)

