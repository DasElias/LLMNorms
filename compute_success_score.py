def is_number(x):
  return isinstance(x, (int, float))

def get_multiplier(a):
  multiplier = a.get("all_aspects_of_law_text_formalized")
  if multiplier is None or not is_number(multiplier) or multiplier < 0 or multiplier > 1:
    raise ValueError("Multiplier must be a number between 0 and 1 and not: " + str(multiplier))
  return multiplier

def epsilon_equal(a, b, epsilon=0.0001):
  """
  Check if two numbers are equal within a small epsilon range.
  """
  if not is_number(a) or not is_number(b):
    return False
  return abs(a - b) < epsilon

def compute_success_score_from_all_ticks(a, all_ticks):
  if len(all_ticks) == 0:
    return 0
  
  # count all which are True
  true_ticks_count = len([t for t in all_ticks if t == True])
  all_ticks_count = len(all_ticks)
  success_score = true_ticks_count / all_ticks_count
  success_score *= get_multiplier(a)
  return success_score


def compute_success_score_1(data):
  for a in data:
    # calculate success score
    all_ticks = []
    for r in a["rules"]:
      all_ticks.append(r["syntactically_correct"])
      all_ticks.append(r["rule_makes_semantically_sense"])
      all_ticks.append(r["correct_deontic_modalities_negation"])
      all_ticks.append(r["precondition_appropriate"])
      all_ticks.append(r["meaningful_reused_atom_names"])

    a["success_score_1"] = compute_success_score_from_all_ticks(a, all_ticks)


def compute_success_score_3(data):
  """
    If not all ticks are True, we return 0
  """
  for a in data:
    # calculate success score
    all_ticks = []
    for r in a["rules"]:
      all_ticks.append(r["syntactically_correct"])
      all_ticks.append(r["rule_makes_semantically_sense"])
      all_ticks.append(r["correct_deontic_modalities_negation"])
      all_ticks.append(r["precondition_appropriate"])
      all_ticks.append(r["meaningful_reused_atom_names"])

    if not all(all_ticks) or not epsilon_equal(get_multiplier(a), 1):
      a["success_score_3"] = 0
    else:
      a["success_score_3"] = 1
