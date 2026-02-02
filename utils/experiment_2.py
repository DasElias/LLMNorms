import xml.etree.ElementTree as ET
from utils.file_utils import get_goldstandard_path, get_experiment_path
from rich.console import Console
from utils.experiment_utils import gen_output_paragraph, gen_error_paragraph

console = Console(highlight=False)

def transform_file_to_evaluation_xml(experiment_number: str, experiment_name: str, identification: str) -> None:
  goldstandard_path = get_goldstandard_path()
  input_path = get_experiment_path(experiment_number, experiment_name) / f"raw_{identification}.xml"
  output_path = get_experiment_path(experiment_number, experiment_name) / f"evaluation_{identification}.xml"

  goldstandard_tree = ET.parse(goldstandard_path)
  goldstandard_root = goldstandard_tree.getroot()

  input_tree = ET.parse(input_path)
  input_root = input_tree.getroot()

  output_root = ET.Element("Paragraphs")

  for paragraph in goldstandard_root.findall("Paragraph"):
    paragraph_label = paragraph.get("paragraphLabel")
    input_paragraph = input_root.find(f".//Paragraph[@paragraphLabel='{paragraph_label}']")

    paragraph_relevant_text = paragraph.find("RelevantText").text

    if input_paragraph is not None:
      output_paragraph = gen_output_paragraph(paragraph_label, paragraph_relevant_text)
      gen_elem = ET.SubElement(output_paragraph, "Generated")
      gen_elem.append(input_paragraph)
    else:
      output_paragraph = gen_error_paragraph(paragraph_label, paragraph_relevant_text)

    output_root.append(output_paragraph)

  output_tree = ET.ElementTree(output_root)
  ET.indent(output_tree, space="  ", level=0)
  output_tree.write(output_path, encoding="utf-8", xml_declaration=True)