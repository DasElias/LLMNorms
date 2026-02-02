import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.OpenRouterModel import OpenRouterModel
from utils.experiment_1 import process_file
from experiment_data import get_experiment_number, get_experiment_name

model = OpenRouterModel("moonshotai/kimi-k2-thinking")
identification = "kimi_k2_thinking"
workers = 4
process_file(model, get_experiment_number(), get_experiment_name(), identification, workers)
