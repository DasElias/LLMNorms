from abc import ABC, abstractmethod

class LanguageModelWrapper(ABC):
  @abstractmethod
  def generate(self, system_prompt: str, user_prompt: str) -> dict:
    pass