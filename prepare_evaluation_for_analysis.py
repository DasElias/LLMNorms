import openpyxl
import re
import json
from compute_success_score import compute_success_score_1, compute_success_score_3
from utils.file_utils import get_root_path
from rich.console import Console

console = Console(highlight=False)

input_file = get_root_path() / "evaluation.xlsx"
output_file = get_root_path() / "areas.json"


def print_warning(message):
  console.print(message, style="yellow")

def print_error(message):
  console.print(message, style="red")

def print_success(message):
  console.print(message, style="green")

def prepare_data_for_analysis(input_file, output_file):
  wb = openpyxl.load_workbook(input_file, data_only=True)

  areas = []

  for ws in wb.worksheets:
    rule_name = ws.title

    experiment_data = None

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=8):
      rule = row[0].value

      if rule is None:
        continue

      if rule.startswith("Experiment"):
        if experiment_data is not None:
          if experiment_data["rules"] == []:
            print_warning(f"Rule {experiment_data["rule_name"]}, Experiment String {experiment_data["experiment_string"]}: No rules found")

        pattern = r"Experiment (\d+) \(([^)]+)\):\s*(\S+)"
        match = re.match(pattern, rule)
        if match:
          experiment_number = match.group(1)
          experiment_name = match.group(2)

          experiment_data = {
            "rule_name": rule_name,
            "experiment": f"{experiment_number} ({experiment_name})",
            "experiment_number": experiment_number,
            "experiment_name": experiment_name,
            "output_suffix": match.group(3),
            "experiment_string": rule,
            "rules": []
          }

          areas.append(experiment_data)
        else:
          print_error(f"Could not parse the string {rule}")
      elif experiment_data is not None:
        all_aspects_of_law_text_formalized = row[1].value
        syntactically_correct = row[2].value
        rule_makes_semantically_sense = row[3].value
        correct_deontic_modalities_negation = row[4].value
        precondition_appropriate = row[5].value
        meaningful_reused_atom_names = row[6].value

        if len(experiment_data["rules"]) == 0:
          if all_aspects_of_law_text_formalized is None:
            print_warning(f"Rule {experiment_data["rule_name"]}, Experiment String {experiment_data["experiment_string"]}: All Aspects of Law Text formalized is not filled out")
          else:
            experiment_data["all_aspects_of_law_text_formalized"] = all_aspects_of_law_text_formalized

        # perform validation of the boolean flags
        flags = [syntactically_correct, rule_makes_semantically_sense, correct_deontic_modalities_negation, precondition_appropriate, meaningful_reused_atom_names]
        false_encountered = False
        for f in flags:
          if false_encountered:
            # false_encountered
            if f is not None:
              print_warning(f"Rule {experiment_data["rule_name"]}, Experiment String {experiment_data["experiment_string"]}: Table seems not correctly formated as a value different from None appears after FALSCH ({f})")
          else:
            # not false_encountered
            if f == False:
              false_encountered = True
            elif f is None:
              print_warning(f"Rule {experiment_data["rule_name"]}, Experiment String {experiment_data["experiment_string"]}: Table seems not correctly formated as None appears before FALSCH ({f})")


        experiment_data["rules"].append({
          "rule": rule,
          "syntactically_correct": syntactically_correct,
          "rule_makes_semantically_sense": rule_makes_semantically_sense,
          "correct_deontic_modalities_negation": correct_deontic_modalities_negation,
          "precondition_appropriate": precondition_appropriate,
          "meaningful_reused_atom_names": meaningful_reused_atom_names
        })


      # else we are looking at the original rules, not relevant for the evaluation

  compute_success_score_1(areas)
  compute_success_score_3(areas)
  
  # JSON serialize "areas" and write to file
  with open(output_file, "w") as file:
    json.dump(areas, file, indent=2)

prepare_data_for_analysis(input_file, output_file)