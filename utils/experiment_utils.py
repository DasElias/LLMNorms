import xml.etree.ElementTree as ET
from utils.file_utils import get_experiment_path
import re

def gen_output_paragraph(paragraph_label: str, relevant_text: str) -> ET.Element:
  paragraph_elem = ET.Element("Paragraph", attrib={"paragraphLabel": paragraph_label})
  relevant_text_elem = ET.SubElement(paragraph_elem, "RelevantText")
  relevant_text_elem.text = relevant_text
  return paragraph_elem

def gen_error_paragraph(paragraph_label: str, relevant_text: str) -> ET.Element:
  paragraph_elem = gen_output_paragraph(paragraph_label, relevant_text)
  paragraph_elem.set("processingError", "true")
  return paragraph_elem

def read_prompt(major_experiment: str, minor_experiment: str) -> str:
  prompt_path = get_experiment_path(major_experiment, minor_experiment) / "prompt.txt"
  with open(prompt_path, 'r', encoding='utf-8') as file:
    return file.read()
  
def clean_response(response: str) -> str:
  if response is None or response.strip() == "":
    raise ValueError("Response is empty or None")

  start_index = response.find('<')
  end_index = response.rfind('>')

  if start_index != -1 and end_index != -1 and end_index > start_index:
    return response[start_index : end_index + 1]
  else:
    raise ValueError("No valid XML structure found in response")
  
def extract_atoms_from_rule_line(rule_line):
  # 1. Find all occurrences of the pattern (\w+)(X)
  # This ignores the '-' prefix and only captures the word inside the group
  raw_matches = re.findall(r'-?(\w+)\(X\)', rule_line)
  
  cleaned_atoms = []
  
  for atom in raw_matches:
    # 2. Insert spaces:
    # - Between a lowercase/digit and an Uppercase letter
    # - Between a letter and a Digit
    spaced = re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[a-zA-Z])(?=[0-9])', ' ', atom)
    
    # 3. Lowercase and add to our list
    cleaned_atoms.append(spaced.lower().strip())
    
  return cleaned_atoms

def convert_to_camel_case_atom(text):
  # 1. Remove any non-alphanumeric characters and split by whitespace
  # This handles extra spaces or punctuation if they exist
  words = re.findall(r'[a-zA-Z0-9]+', text)
  
  if not words:
      return ""

  # 2. Process the words:
  # First word stays lowercase, subsequent words get Capitalized
  first_word = words[0].lower()
  other_words = [word.capitalize() for word in words[1:]]
  
  # 3. Join and add the (X) suffix
  camel_case_str = first_word + "".join(other_words)
  return f"{camel_case_str}(X)"