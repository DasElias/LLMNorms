from utils.LanguageModelWrapper import LanguageModelWrapper
from utils.LanguageModel import LanguageModel

class StatelessLanguageModel(LanguageModelWrapper):
  def __init__(self, model: LanguageModel):
    self.model = model

  def generate(self, system_prompt: str, user_prompt: str) -> dict:
    return self.model.generate(system_prompt, [{"role": "user", "content": user_prompt}])