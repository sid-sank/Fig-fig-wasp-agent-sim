import os
import config_parser
from setup import setup
from Simulation import simulate

root = os.path.dirname(__file__)
os.makedirs(os.path.join(root, "results"), exist_ok = True)

for path in os.listdir(os.path.join(root, "configs")):
	if os.path.isfile(path):
		continue
	if path == "config_template.yaml":
		continue
	print(f'Scenario: {path}')
	config = config_parser.load_config(os.path.join(root, "configs", path))
	su = setup(config)
	output_path = os.path.join(root, "results", os.path.splitext(path)[0])
	simulate(config, su, output_path)

 