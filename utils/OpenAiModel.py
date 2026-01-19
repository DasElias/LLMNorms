from utils.LanguageModel import LanguageModel
from openai import OpenAI
import os
from dotenv import load_dotenv

class OpenAiModel(LanguageModel):
    def __init__(self, model_name: str):
      load_dotenv()
      self.model_name = model_name
      self.api = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def generate(self, system_prompt: str, messages: list) -> dict:
        response = self.api.responses.create(
            model=self.model_name,
            input=messages,
            instructions=system_prompt,
            reasoning={
               "effort": "high"
            }
        )
        return {
          "text": response.output_text,
          "input_tokens": response.usage.input_tokens,
          "output_tokens": response.usage.output_tokens,
        }
