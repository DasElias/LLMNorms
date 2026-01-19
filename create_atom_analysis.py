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

major_experiment = "5"
minor_experiment = "1"
folder_path = get_experiment_path(major_experiment, minor_experiment)
models_considered = [
  'kimi_k2_thinking',
  # 'mistral_3_large',
  # 'deepseek_v32-claude_sonnet_45',
  # 'deepseek_v32-deepseek_v32',
  # 'deepseek_v32-gemini_pro_3_preview',
  # 'gemini_pro_3_preview-claude_sonnet_45',
  # 'gemini_pro_3_preview-deepseek_v32',
  # 'gemini_pro_3_preview-gemini_pro_3_preview',
  # 'gpt52-claude_sonnet_45',
  # 'gpt52-deepseek_v32',
  # 'gpt52-gemini_pro_3_preview'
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
  output_path = os.path.join(folder_path, f'comparison_analysis_{major_experiment}_{minor_experiment}.xlsx')
  if os.path.exists(output_path):
    console.print(f"File {output_path} already exists. Overwrite? (y/n)", style="red")
    answer = input()
    if answer.lower() != "y":
      console.print("Aborted.", style="bold red")
      return
    else:
      console.print("Overwriting...", style="bold yellow")
    
  wb.save(os.path.join(folder_path, f'comparison_analysis_{major_experiment}_{minor_experiment}.xlsx'))

def extract_atoms_from_rule(expression):
  return re.findall(r'\w+\s*\([^()]*\)', expression)    

def extract_atoms_from_array(rules):
  atoms = []
  for rule in rules:
    new_atoms = extract_atoms_from_rule(rule)
    
    for atom in new_atoms:
      if atom not in atoms:
        atoms.append(atom)

  return atoms

def escape_rule_text(rule):
  rule = rule.strip()
  rule = rule.replace("&gt;", ">")
  if rule.startswith("="):
      return f"'{rule}"
  return rule

def process_file(file_path, wb, model, gs_root):
  tree = ET.parse(file_path)
  root = tree.getroot()  
  ws = wb.create_sheet(title=f"{major_experiment}.{minor_experiment} - {model}"[:31])
  
  all_generated_rules = []
  all_goldstandard_rules = []

  for paragraph in root.findall("Paragraph"):
    # get paragraph label attribute
    paragraphLabel = paragraph.get("paragraphLabel")

    # extract all generated rules
    generated_element = paragraph.find(".//Generated")
    if generated_element is not None:
      generated_rules = [escape_rule_text(rule) for rule in extract_rule_elements(generated_element)]
    else:
      generated_rules = []
    all_generated_rules.extend(generated_rules)

    gs_paragraph = gs_root.find(f".//Paragraph[@paragraphLabel='{paragraphLabel}']")
    gs_rules = [escape_rule_text(rule.text) for rule in gs_paragraph.findall(".//Simple")]
    all_goldstandard_rules.extend(gs_rules)

  # extract all atoms
  generated_atoms = extract_atoms_from_array(all_generated_rules)
  simple_atoms = extract_atoms_from_array(all_goldstandard_rules)

  # Write data to worksheet
  ws.append(["Dataset Atoms", "Match", "Generated Atoms"])
  
  # Styling column widths
  for col in ['A', 'B', 'C']:
      ws.column_dimensions[col].width = 55

  bold_font = Font(bold=True)
  green_fill = PatternFill(start_color="9DE3AA", end_color="9DE3AA", fill_type="solid")
  border = Border(left=Side(style='thick'))

  # Format Header Row
  for i in range(1, 4):
      cell = ws.cell(row=1, column=i)
      cell.font = bold_font
      cell.fill = green_fill

  # Populate rows
  max_len = max(len(generated_atoms), len(simple_atoms))
  for i in range(max_len):
      s_val = simple_atoms[i] if i < len(simple_atoms) else ""
      g_val = generated_atoms[i] if i < len(generated_atoms) else ""
      ws.append([s_val, "", g_val])

  # Add borders to column C
  for row in range(1, ws.max_row + 1):
      ws.cell(row=row, column=3).border = border

  # Apply Data Validation to Column B
  # Note: We create one validation object and add it to the range for efficiency
  dv = DataValidation(type="list", formula1=f"=$C$2:$C${ws.max_row}", showDropDown=False, allowBlank=True, showErrorMessage=True)
  ws.add_data_validation(dv)
  dv.add(f"B2:B{ws.max_row}")

  # Conditional Formatting: Highlight Duplicates in Column B
  duplicate_font = Font(color="C00000")
  dxf = DifferentialStyle(font=duplicate_font)
  ws.conditional_formatting.add(
      f"B2:B{ws.max_row}", 
      Rule(type="duplicateValues", dxf=dxf)
  )

process_folder(folder_path)



