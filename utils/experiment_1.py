import xml.etree.ElementTree as ET
from utils.file_utils import get_goldstandard_path, get_experiment_path
from utils.LanguageModel import LanguageModel
from utils.StatelessLanguageModel import StatelessLanguageModel
import argparse
from rich.console import Console
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from utils.experiment_utils import gen_output_paragraph, gen_error_paragraph, read_prompt

console = Console(highlight=False)

def process_paragraph(language_model: StatelessLanguageModel, system_prompt: str, paragraph: ET.Element, fix_mode: bool, verbose: bool, statistics: dict, stats_lock: threading.Lock) -> ET.Element:
  paragraph_label = paragraph.get("paragraphLabel")
  if paragraph_label is None:
    raise ValueError("Paragraph element missing 'paragraphLabel' attribute.")

  # skip paragraphs that are already processed
  if fix_mode:
    gen_elem = paragraph.find("Generated")
    if gen_elem is not None and len(gen_elem) > 0:
      console.print(f"Skipping paragraph {paragraph.get('paragraphLabel')} as it already has generated content.", style="grey50")
      return paragraph

  # extract relevant text
  relevant_text = paragraph.find("RelevantText")
  if relevant_text is None or not relevant_text.text or relevant_text.text.strip() == "":
    raise ValueError(f"Paragraph {paragraph_label} missing 'RelevantText' or it is empty.")
  
  user_prompt = relevant_text.text.strip()

  if verbose:
    console.print(f"Processing paragraph {paragraph_label} with input:\n{user_prompt}", style="grey50")
  else:
    console.print(f"Processing paragraph {paragraph_label}...", style="grey50")

  # query LLM
  try:
    response_dict = language_model.generate(system_prompt, user_prompt)
    response = response_dict.get("text", "")
    with stats_lock:
      statistics["input_tokens"] += response_dict.get("input_tokens", 0)
      statistics["output_tokens"] += response_dict.get("output_tokens", 0)
  except Exception as e:
    with stats_lock:
      statistics["errors"] += 1
    console.print(f"Error querying language model for paragraph {paragraph.get('paragraphLabel')}: {e}", style="red")
    return gen_error_paragraph(paragraph_label, user_prompt)
  
  response = response.replace("```xml", "").replace("```", "").strip()

  if response is None or response.strip() == "":
    with stats_lock:
      statistics["errors"] += 1
    console.print(f"Language model returned empty response for paragraph {paragraph.get('paragraphLabel')}.", style="yellow")
    return gen_error_paragraph(paragraph_label, user_prompt)
  
  if verbose:
    console.print(f"Received response for paragraph {paragraph.get('paragraphLabel')}:\n{response}", style="grey50")
  # store response
  try:
    start_index = response.find('<')
    end_index = response.rfind('>')

    if start_index != -1 and end_index != -1 and end_index > start_index:
      clean_response = response[start_index : end_index + 1]
    else:
      raise ValueError("No valid XML structure found in response")
    
    gen_elem = ET.SubElement(paragraph, "Generated")
    root = ET.fromstring(clean_response)
    gen_elem.append(root)
    final_result = gen_output_paragraph(paragraph_label, user_prompt)
    final_result.append(gen_elem)
    return final_result
  except Exception as e:
    with stats_lock:
      statistics["errors"] += 1
    console.print(f"Error storing response for paragraph {paragraph.get('paragraphLabel')}: {e}", style="red")
    console.print(f"Response was:\n{repr(response)}", style="red")
    return gen_error_paragraph(paragraph_label, user_prompt)
  

def process_file(language_model: LanguageModel, experiment_number: str, experiment_name: str, identification: str, workers: int) -> None:
  parser = argparse.ArgumentParser(description="Evaluate LLMs on the gold standard dataset.")
  parser.add_argument("--fix", action="store_true", help="Reprocess only failed paragraphs in the output file.")
  parser.add_argument("--verbose", action="store_true", help="Enable verbose output.")
  args = parser.parse_args()
  
  output_file = get_experiment_path(experiment_number, experiment_name) / f"evaluation_{identification}.xml"
  input_path = get_goldstandard_path() if not args.fix else output_file
  prompt_content = read_prompt(experiment_number, experiment_name)

  tree = ET.parse(input_path)
  root = tree.getroot()

  paragraphs = list(root.findall("Paragraph"))

  output_root = ET.Element("Paragraphs")
  statistics = {"errors": 0, "input_tokens": 0, "output_tokens": 0}
  stats_lock = threading.Lock()
  results: list[ET.Element | None] = [None] * len(paragraphs)
  stateless_model = StatelessLanguageModel(language_model)

  with ThreadPoolExecutor(max_workers=workers) as executor:
    future_to_idx = {
      executor.submit(
        process_paragraph,
        stateless_model,
        prompt_content,
        paragraph,
        args.fix,
        args.verbose,
        statistics,
        stats_lock,
      ): i
      for i, paragraph in enumerate(paragraphs)
    }

    for future in as_completed(future_to_idx):
      idx = future_to_idx[future]
      try:
        results[idx] = future.result()
      except Exception as e:
        console.print(f"Unexpected error processing paragraph: {e}", style="red")
        raise e

  # Now write out in the original order
  for elem in results:
    output_root.append(elem)

  if statistics["errors"] > 0:
    console.print(f"Processing completed with {statistics['errors']} errors.", style="red")
  else:
    console.print("Processing completed without errors.", style="green")

  console.print(f"Total input tokens: {statistics['input_tokens']}", style="blue")
  console.print(f"Total output tokens: {statistics['output_tokens']}", style="blue")

  output_tree = ET.ElementTree(output_root)
  ET.indent(output_tree, space="  ", level=0)
  output_tree.write(output_file, encoding="utf-8", xml_declaration=True)