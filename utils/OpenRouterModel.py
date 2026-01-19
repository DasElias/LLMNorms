from utils.LanguageModel import LanguageModel
from openai import OpenAI
import os
from dotenv import load_dotenv
from rich import get_console
import time

console = get_console()


class OpenRouterModel(LanguageModel):

  def __init__(self, model_name: str):
    load_dotenv()
    self.model_name = model_name
    self.api = OpenAI(
      base_url="https://openrouter.ai/api/v1",
      api_key=os.getenv("OPENROUTER_API_KEY")
    )

  def generate(self, system_prompt: str, messages: list) -> dict:
    last_error = None
    max_retries = 3

    for attempt in range(1, max_retries + 1):
      try:
        response = self.api.chat.completions.create(
          model=self.model_name, 
          messages=[
            {
              "role": "system",
              "content": system_prompt
            }, 
            *messages
          ], 
          max_tokens=20000, 
          extra_body={
            "reasoning": {
              "effort": "high"
            }
          }
        )

        if not response or not getattr(response, "choices", None):
          raise ValueError("Response has no choices")

        message = response.choices[0].message
        if not message or not getattr(message, "content", None):
          raise ValueError("Response choice has no message content")

        return {
          "text": response.choices[0].message.content,
          "input_tokens": response.usage.prompt_tokens if response.usage else None,
          "output_tokens": response.usage.completion_tokens if response.usage else None,
        }

      except Exception as e:
        last_error = e
        console.print(f"[LLM retry {attempt}/{max_retries}] {e}", style="bold yellow")

        # simple exponential backoff
        time.sleep(2**attempt)

    # If we reach here, all retries failed
    console.print(f"[LLM failed after {max_retries} retries] {last_error}", style="bold red")
    raise RuntimeError(
      f"LLM failed after {max_retries} retries. Last error: {last_error}"
    )
