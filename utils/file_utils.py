from pathlib import Path

def get_root_path() -> Path:
  return Path(__file__).resolve().parent.parent

def get_goldstandard_path() -> Path:
  return get_root_path() / "goldstandard.xml"

def get_experiment_path(major_experiment: str, minor_experiment: str) -> Path:
  return get_root_path() / f"Experiment_{major_experiment}" / f"Experiment_{major_experiment}_{minor_experiment}"