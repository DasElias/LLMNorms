import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from utils.OpenRouterModel import OpenRouterModel
from utils.experiment_1 import process_file
from experiment_data import get_major_experiment, get_minor_experiment

model = OpenRouterModel("mistralai/mistral-large-2512")
identification = "mistral_3_large"
workers = 4
process_file(model, get_major_experiment(), get_minor_experiment(), identification, workers)
