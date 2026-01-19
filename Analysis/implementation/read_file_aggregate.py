from implementation.parameters import get_input_files
import json

def read_file_aggregate():
  input_file = get_input_files()
  data = []
  for file in input_file:
    with open(file, "r") as file:
      data_part = json.load(file)
      data.extend(data_part)

  return data