import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.OpenRouterModel import OpenRouterModel
from utils.experiment_3 import process_file
from experiment_data import get_experiment_number, get_experiment_name

model = OpenRouterModel("moonshotai/kimi-k2-thinking")
identification = "kimi_k2_thinking"
process_file(model, get_experiment_number(), get_experiment_name(), identification)
