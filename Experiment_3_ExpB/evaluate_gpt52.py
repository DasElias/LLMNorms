import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.OpenAiModel import OpenAiModel
from utils.experiment_3 import process_file
from experiment_data import get_experiment_number, get_experiment_name

model = OpenAiModel("gpt-5.2-2025-12-11")
identification = "gpt52"
process_file(model, get_experiment_number(), get_experiment_name(), identification)
