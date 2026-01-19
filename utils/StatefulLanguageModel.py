from utils.LanguageModelWrapper import LanguageModelWrapper
from utils.LanguageModel import LanguageModel
import xml.etree.ElementTree as ET
from rich import get_console
from utils.experiment_utils import clean_response

console = get_console()

class StatefulLanguageModel(LanguageModelWrapper):
  def __init__(self, model: LanguageModel):
    self.model = model
    self.history = []

  def generate(self, system_prompt: str, user_prompt: str) -> dict:
    self.history.append({"role": "user", "content": user_prompt})

    last_exception = None
    for attempt in range(3):
      response = self.model.generate(system_prompt, self.history)
      text = response.get("text", "")

      try:
        cleaned = clean_response(text)
        xml_root = ET.fromstring(cleaned)
        # success
        self.history.append({"role": "assistant", "content": cleaned})
        response["xml"] = xml_root
        return response

      except ET.ParseError as e:
        console.print(f"Attempt {attempt + 1} to parse model response as XML failed. Retrying...", style="yellow")
        console.print(f"Response was:\n{text}", style="grey50")
        last_exception = e

    # All retries failed
    raise ValueError(
        f"Failed to parse model response as XML after 3 attempts"
    ) from last_exception