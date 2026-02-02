from pathlib import Path

def get_root_path() -> Path:
  return Path(__file__).resolve().parent.parent

def get_goldstandard_path() -> Path:
  return get_root_path() / "goldstandard.xml"

def get_experiment_path(experiment_number: str, experiment_name: str) -> Path:
  return get_root_path() / f"Experiment_{experiment_number}_{experiment_name}"

def truncate_experiment_name(experiment_name: str) -> str:
  return experiment_name[:4]