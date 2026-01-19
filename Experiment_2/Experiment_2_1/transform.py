import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from utils.experiment_2 import transform_file_to_evaluation_xml
from experiment_data import get_major_experiment, get_minor_experiment

identifications = ["claude_sonnet_45", "deepseek_v32", "gemini_pro_3_preview", "gpt_oss_120b", "gpt52"]
for identification in identifications:
  print(f"Processing identification: {identification}")
  transform_file_to_evaluation_xml(get_major_experiment(), get_minor_experiment(), identification)