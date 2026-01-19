import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
from utils.file_utils import get_root_path

def get_input_files():
  return [
    get_root_path() / "areas.json"
  ]

def get_output_folder():
  return get_root_path() / "Analysis" / "output_general"

def get_output_file(file):
  base_filename = os.path.basename(file)
  name_without_ext = os.path.splitext(base_filename)[0]
  png_filename = name_without_ext + ".png"
  output_file = get_root_path() / "Analysis" / "output_general" / png_filename
  return output_file