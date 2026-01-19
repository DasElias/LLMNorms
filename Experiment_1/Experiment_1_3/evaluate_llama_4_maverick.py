import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from utils.OpenRouterModel import OpenRouterModel
from utils.experiment_1 import process_file
from experiment_data import get_major_experiment, get_minor_experiment

model = OpenRouterModel("meta-llama/llama-4-maverick")
identification = "llama_4_maverick"
workers = 4
process_file(model, get_major_experiment(), get_minor_experiment(), identification, workers)
