from utils.LanguageModel import LanguageModel
import anthropic
import os
from dotenv import load_dotenv
from pprint import pprint

class AnthropicModel(LanguageModel):
    def __init__(self, model_name: str):
      load_dotenv()
      self.model_name = model_name
      self.api = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    def generate(self, system_prompt: str, messages: list) -> dict:
      full_text = ""
      input_tokens = 0
      output_tokens = 0

      with self.api.messages.stream(
        model=self.model_name,
        max_tokens=4096 * 6,
        system=system_prompt,
        messages=messages,
        thinking={
          "type": "enabled",
          "budget_tokens": 4096 * 4,
        }
      ) as stream:
        for text in stream.text_stream:
          full_text += text
        
        final_message = stream.get_final_message()
        input_tokens = final_message.usage.input_tokens
        output_tokens = final_message.usage.output_tokens

        return {
            "text": full_text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }
