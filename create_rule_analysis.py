import openpyxl
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, Rule
from openpyxl.styles.differential import DifferentialStyle
import os
import re
from rich.console import Console
from utils.file_utils import get_experiment_path, get_goldstandard_path
from xml.etree import ElementTree as ET


console = Console(highlight=False)

experiment_number = "4"
experiment_name = "Refinement"
folder_path = get_experiment_path(experiment_number, experiment_name)
models_considered = [
  'kimi_k2_thinking-gpt52',
  'gemini_pro_3_preview-gpt52',
  'deepseek_v32-gpt52',
  'gpt52-gpt52',
  'gpt_oss_120b-gpt52',
  'claude_sonnet_45-gpt52'
]

def extract_rule_elements(generated_element):
  return [rule.text for rule in generated_element.findall(".//Rule")]

def process_folder(folder_path):
  # first, read goldstandard
  gs_tree = ET.parse(get_goldstandard_path())
  gs_root = gs_tree.getroot()

  # create new workbook
  wb = openpyxl.Workbook()
  wb.remove(wb.active)

  for file in os.listdir(folder_path):
    if file.endswith('.xml'):
      match = re.search(r"evaluation_(.+?)\.xml", file)
      if match:
        model = match.group(1)
        if model not in models_considered:
          console.print(f"Model {model} not in considered models. Skipping {file}...", style="blue")
        else:
          console.print(f"Processing {model}...")
          process_file(os.path.join(folder_path, file), wb, model, gs_root)
      else:
        console.print(f"Skipping {file}...", style="blue")

  # if the file already exists, safety check
  output_path = os.path.join(folder_path, f'conclusion_analysis_{experiment_number}_{experiment_name}.xlsx')
  if os.path.exists(output_path):
    console.print(f"File {output_path} already exists. Overwrite? (y/n)", style="red")
    answer = input()
    if answer.lower() != "y":
      console.print("Aborted.", style="bold red")
      return
    else:
      console.print("Overwriting...", style="bold yellow")
    
  wb.save(output_path)

def escape_rule_text(rule):
  rule = rule.strip()
  rule = rule.replace("&gt;", ">")
  if rule.startswith("="):
      return f"'{rule}"
  return rule

def process_file(file_path, wb, model, gs_root):
  tree = ET.parse(file_path)
  root = tree.getroot()  
  ws = wb.create_sheet(title=f"E{experiment_number} - {model}"[:31])
  
  # write header data to worksheet
  ws.append(["Dataset Rules", "Conclusion?", "Full?", "Generated Rules"])
  ws.column_dimensions['A'].width = 105
  ws.column_dimensions['B'].width = 12
  ws.column_dimensions['C'].width = 12
  ws.column_dimensions['D'].width = 105

  bold_font = Font(bold=True)
  green_fill = PatternFill(start_color="9DE3AA", end_color="9DE3AA", fill_type="solid")
  light_green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
  border = Border(left=Side(style='thick'))
  text_wrap_alignment = Alignment(wrap_text=True)

  # format first row
  first_row = ws.row_dimensions[1]
  first_row.font = bold_font
  first_row.fill = green_fill
  for i in range(1, 5):
    ws.cell(row=1, column=i).font = bold_font
    ws.cell(row=1, column=i).fill = green_fill

  for paragraph in root.findall("Paragraph"):
    # get paragraph label attribute
    paragraphLabel = paragraph.get("paragraphLabel")

    # write sub-header for paragraph
    ws.append([paragraph.get('paragraphLabel')])
    for i in range(1, 5):
      ws.cell(row=ws.max_row, column=i).font = bold_font
      ws.cell(row=ws.max_row, column=i).fill = light_green_fill
    ws.row_dimensions[ws.max_row].font = bold_font
    ws.row_dimensions[ws.max_row].fill = light_green_fill

    # extract all generated rules
    generated_element = paragraph.find(".//Generated")
    if generated_element is not None:
      generated_rules = [escape_rule_text(rule) for rule in extract_rule_elements(generated_element)]
    else:
      generated_rules = []

    gs_paragraph = gs_root.find(f".//Paragraph[@paragraphLabel='{paragraphLabel}']")
    goldstandard_rules = [escape_rule_text(rule.text) for rule in gs_paragraph.findall(".//Simple")]

    for i in range(max(len(goldstandard_rules), len(generated_rules))):
      gs_rule = goldstandard_rules[i] if i < len(goldstandard_rules) else ""
      gen_rule = generated_rules[i] if i < len(generated_rules) else ""
      ws.append([gs_rule, "", "", gen_rule])
      ws.cell(row=ws.max_row, column=1).alignment = text_wrap_alignment
      ws.cell(row=ws.max_row, column=4).alignment = text_wrap_alignment
  
  # Add borders to column D
  for row in range(1, ws.max_row + 1):
      ws.cell(row=row, column=4).border = border

  # apply data validation to column B and C
  dv = DataValidation(type="list", formula1='"WAHR,FALSCH"', allow_blank=True, showDropDown=False, showErrorMessage=True)
  ws.add_data_validation(dv)
  dv.add(f"B2:B{ws.max_row}")
  dv.add(f"C2:C{ws.max_row}")

  # if the value in column C is WAHR even though the value in column B is FALSCH or not set, highlight in red
  invalid_font = Font(color="C00000")
  dxf = DifferentialStyle(font=invalid_font)
  rule = Rule(type="expression", dxf=dxf, stopIfTrue=True)
  rule.formula = ['AND($C2=TRUE, OR($B2=FALSE, $B2=""))']
  ws.conditional_formatting.add(f"C2:C{ws.max_row}", rule)

process_folder(folder_path)