import xml.etree.ElementTree as ET
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
from utils.file_utils import get_experiment_path, get_root_path, truncate_experiment_name
from rich.console import Console

console = Console(highlight=False)

experiment_number = "4"
experiment_name = "Refinement"
models = [
  "claude_sonnet_45-claude_sonnet_45", "claude_sonnet_45-deepseek_v32", "claude_sonnet_45-gemini_pro_3_preview", "claude_sonnet_45-gpt52", "claude_sonnet_45-gpt_oss_120b", "claude_sonnet_45-kimi_k2_thinking",
  "deepseek_v32-gpt52", "deepseek_v32-gpt_oss_120b",
  "gemini_pro_3_preview-gpt52", "gemini_pro_3_preview-gpt_oss_120b",
  "gpt52-gpt52", "gpt52-gpt_oss_120b",
  "gpt_oss_120b-claude_sonnet_45", "gpt_oss_120b-deepseek_v32", "gpt_oss_120b-gemini_pro_3_preview", "gpt_oss_120b-gpt52", "gpt_oss_120b-gpt_oss_120b", "gpt_oss_120b-kimi_k2_thinking",
  "kimi_k2_thinking-gpt52", "kimi_k2_thinking-gpt_oss_120b"
]
output_file = get_root_path() / "evaluation.xlsx"

def extract_rule_elements(generated_element):
  return [rule.text for rule in generated_element.findall(".//Rule")]

def escape_rule_text(rule):
  rule = rule.strip()
  rule = rule.replace("&gt;", ">")
  if rule.startswith("="):
      return f"'{rule}"
  return rule

def apply_formatting_c_g(ws, min_row, max_row):
  range = f"C{min_row}:G{max_row}"
  dv = DataValidation(type="list", formula1='"WAHR,FALSCH"', showDropDown=False, allow_blank=True, showErrorMessage=True)
  ws.add_data_validation(dv)
  dv.add(range)

  false_format = Font(color="9C0006")
  rule = CellIsRule(operator="equal", formula=[False], font=false_format)
  worksheet.conditional_formatting.add(range, rule)


def apply_formatting_col_b(ws, min_row, max_row):
  range = f"B{min_row}:B{max_row}"

  # data validation for column B
  dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="1", allow_blank=True, showErrorMessage=True)
  ws.add_data_validation(dv)
  dv.add(range)

  # conditional formatting for column B
  false_format = Font(color="9C0006")
  rule_smaller_than_1 = CellIsRule(
    operator="lessThan",
    formula=["1"],
    font=false_format
  )
  ws.conditional_formatting.add(range, rule_smaller_than_1)

  rule_equal_false = CellIsRule(
    operator="equal",
    formula=["FALSE"],
    font=false_format
  )
  ws.conditional_formatting.add(range, rule_equal_false)

  worksheet.merge_cells(start_row=min_row, start_column=2, end_row=max_row, end_column=2)
  top_left_cell = worksheet.cell(row=min_row, column=2)
  top_left_cell.alignment = center_alignment
  top_left_cell.number_format = "0%"

workbook = load_workbook(output_file)

# iterate over key-value pairs of the source_data dictionary
for output_suffix in models:
  # read input file
  input_file = get_experiment_path(experiment_number, experiment_name) / f"evaluation_{output_suffix}.xml"
  tree = ET.parse(input_file)
  root = tree.getroot()

  for paragraph in root.findall("Paragraph"):
    paragraph_label = paragraph.get('paragraphLabel')
    if paragraph_label in workbook.sheetnames:
      worksheet = workbook[paragraph_label]
    else:
      console.print(f"Worksheet {paragraph_label} does not exist in the workbook. Aborting.", style="red")
      exit(1)

    generated_element = paragraph.find(".//Generated")
    if generated_element is not None:
      generated_rules = extract_rule_elements(generated_element)
    else:
      generated_rules = []

    green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    bold_font = Font(bold=True)
    center_alignment = Alignment(horizontal="center", vertical="center")
    wrap_alignment = Alignment(wrap_text=True, vertical="center")

    header_string = f"Experiment {experiment_number} ({truncate_experiment_name(experiment_name)}): {output_suffix}"

    if header_string in [cell.value for cell in worksheet["A"]]:
      console.print(f"Header \"{header_string}\" already exists in worksheet {paragraph_label}. Aborting.", style="red")
      exit(2)

    first_row_data = [header_string]
    worksheet.append(first_row_data)
    first_row_index = worksheet.max_row
    
    first_row = worksheet.row_dimensions[first_row_index]
    first_row.fill = green_fill
    first_row_first_cell = worksheet.cell(row=first_row_index, column=1)
    first_row_first_cell.fill = green_fill
    first_row_first_cell.font = bold_font
    first_row_first_cell.alignment = center_alignment

    for rule in generated_rules:
      rule_text = escape_rule_text(rule)
      if rule_text.strip() == "":
        continue

      worksheet.append([rule_text])
      rule_row_index = worksheet.max_row

      first_cell = worksheet.cell(row=rule_row_index, column=1)
      last_cell = worksheet.cell(row=rule_row_index, column=8)
      first_cell.alignment = wrap_alignment
      last_cell.alignment = wrap_alignment

    if len(generated_rules) > 0:
      min_row = first_row_index + 1
      max_row = rule_row_index
      
      apply_formatting_c_g(worksheet, min_row, max_row)
      apply_formatting_col_b(worksheet, min_row, max_row)

workbook.save(output_file)