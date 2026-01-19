import xml.etree.ElementTree as ET
from utils.file_utils import get_goldstandard_path, get_experiment_path
from utils.LanguageModel import LanguageModel
from utils.StatefulLanguageModel import StatefulLanguageModel
import argparse
from rich import get_console, reconfigure
from utils.experiment_utils import gen_output_paragraph, gen_error_paragraph, read_prompt, clean_response, extract_atoms_from_rule_line
import traceback

reconfigure(highlight=False)
console = get_console()

def process_paragraph(language_model: StatefulLanguageModel, system_prompt: str, paragraph: ET.Element, verbose: bool, statistics: dict) -> ET.Element:
  paragraph_label = paragraph.get("paragraphLabel")
  if paragraph_label is None:
    raise ValueError("Paragraph element missing 'paragraphLabel' attribute.")

  # extract relevant text
  relevant_text = paragraph.find("RelevantText")
  if relevant_text is None or not relevant_text.text or relevant_text.text.strip() == "":
    raise ValueError(f"Paragraph {paragraph_label} missing 'RelevantText' or it is empty.")
  
  user_prompt = relevant_text.text.strip()

  if verbose:
    console.print(f"\n\nProcessing paragraph {paragraph_label} with input:\n{user_prompt}")
  else:
    console.print(f"\n\nProcessing paragraph {paragraph_label}...")

  response_dict = language_model.generate(system_prompt, user_prompt)
  response_xml = response_dict.get("xml", None)
  response_text = response_dict.get("text", "")
  statistics["input_tokens"] += response_dict.get("input_tokens", 0)
  statistics["output_tokens"] += response_dict.get("output_tokens", 0)

  if verbose:
    console.print(f"Received response for paragraph {paragraph.get('paragraphLabel')}:\n{response_text}", style="grey50")

  gen_elem = ET.SubElement(paragraph, "Generated")
  gen_elem.append(response_xml)

  final_result = gen_output_paragraph(paragraph_label, user_prompt)
  final_result.append(gen_elem)
  return final_result
  

def process_file(language_model: LanguageModel, major_experiment: str, minor_experiment: str, identification: str) -> None:
  parser = argparse.ArgumentParser(description="Evaluate LLMs on the gold standard dataset.")
  parser.add_argument("--verbose", action="store_true", help="Enable verbose output.")
  args = parser.parse_args()
  
  output_file = get_experiment_path(major_experiment, minor_experiment) / f"evaluation_{identification}.xml"
  input_path = get_goldstandard_path()
  prompt_content = read_prompt(major_experiment, minor_experiment)

  tree = ET.parse(input_path)
  root = tree.getroot()

  paragraphs = list(root.findall("Paragraph"))

  output_root = ET.Element("Paragraphs")
  statistics = {"errors": 0, "input_tokens": 0, "output_tokens": 0}
  statelful_model = StatefulLanguageModel(language_model)

  for paragraph in paragraphs:
    processed_paragraph = process_paragraph(statelful_model, prompt_content, paragraph, args.verbose, statistics)
    output_root.append(processed_paragraph)

  if statistics["errors"] > 0:
    console.print(f"Processing completed with {statistics['errors']} errors.", style="red")
  else:
    console.print("Processing completed without errors.", style="green")

  console.print(f"Total input tokens: {statistics['input_tokens']}", style="blue")
  console.print(f"Total output tokens: {statistics['output_tokens']}", style="blue")

  output_tree = ET.ElementTree(output_root)
  ET.indent(output_tree, space="  ", level=0)
  output_tree.write(output_file, encoding="utf-8", xml_declaration=True)