import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from utils.AnthropicModel import AnthropicModel
from utils.experiment_1 import process_file
from experiment_data import get_major_experiment, get_minor_experiment

model = AnthropicModel("claude-sonnet-4-5")
identification = "claude_sonnet_45"
workers = 1
process_file(model, get_major_experiment(), get_minor_experiment(), identification, workers)
