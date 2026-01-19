import xml.etree.ElementTree as ET
from utils.file_utils import get_goldstandard_path, get_experiment_path
from rich.console import Console
from utils.experiment_utils import gen_output_paragraph, gen_error_paragraph, read_prompt
from utils.LanguageModel import LanguageModel
from utils.StatelessLanguageModel import StatelessLanguageModel

console = Console(highlight=False)

def send_to_model(language_model: LanguageModel, major_experiment: str, minor_experiment: str, identification: str) -> None:
  input_path = get_experiment_path(major_experiment, minor_experiment) / ".." / "combined_input.xml"
  output_path = get_experiment_path(major_experiment, minor_experiment) / f"raw_{identification}.xml"
  prompt_content = read_prompt(major_experiment, minor_experiment)

  # read input content
  with open(input_path, "r", encoding="utf-8") as file:
    input_content = file.read()

  stateless_model = StatelessLanguageModel(language_model)
  response_dict = stateless_model.generate(prompt_content, input_content)
  response = response_dict.get("text", "")
  input_tokens = response_dict.get("input_tokens", 0)
  output_tokens = response_dict.get("output_tokens", 0)

  if response is None or response.strip() == "":
    console.print("Language model returned empty response for the combined input.", style="red")
    raise ValueError("Empty response from language model.")

  console.print(f"Input tokens: {input_tokens} | Output tokens: {output_tokens}", style="blue")

  # write response to output file
  with open(output_path, "w", encoding="utf-8") as file:
    file.write(response)


def transform_file_to_evaluation_xml(major_experiment: str, minor_experiment: str, identification: str) -> None:
  goldstandard_path = get_goldstandard_path()
  input_path = get_experiment_path(major_experiment, minor_experiment) / f"raw_{identification}.xml"
  output_path = get_experiment_path(major_experiment, minor_experiment) / f"evaluation_{identification}.xml"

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