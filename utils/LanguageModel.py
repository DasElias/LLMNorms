from abc import ABC, abstractmethod

class LanguageModel(ABC):
    @abstractmethod
    def generate(self, system_prompt: str, messages: list) -> dict:
      pass