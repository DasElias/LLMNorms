from implementation.read_file_aggregate import read_file_aggregate
from implementation.parameters import get_output_file
from implementation.plot_utils import *
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

initial_model_mapping = {
  'gpt52': 'GPT-5.2',
  'gemini_pro_3_preview': 'Gemini Pro 3\nPreview',
  'deepseek_v32': 'DeepSeek\nV3.2',
  'kimi_k2_thinking': 'Kimi-K2\nThinking',
  'claude_sonnet_45': 'Claude Sonnet\n4.5',
  'gpt_oss_120b': 'GPT-OSS\n120B',
  'none': 'None'
}
refinement_model_mapping = {k: v.replace('\n', ' ') for k, v in initial_model_mapping.items()}

def show_diagram(file, perfect_formalizations):
  # Read and preprocess data
  data = read_file_aggregate()
  df = pd.DataFrame(data)
  df = truncate_long_output_suffixes(df)

  # Filter for the desired major_experiment
  df = df[df["experiment_number"].isin(["1", "4"])]

  df[['initial_model', 'refinement_model']] = df['output_suffix'].str.split('-', n=1, expand=True)
  df = df[df['initial_model'].isin(["deepseek_v32", "gemini_pro_3_preview", "gpt52", "gpt_oss_120b", "kimi_k2_thinking", "claude_sonnet_45"])]
  df['refinement_model'] = (
    df['refinement_model']
    .fillna('none')          # handles NaN (no '-' present)
    .replace('', 'none')     # handles empty strings
  )

  y = "success_score_1" if not perfect_formalizations else "success_score_3"
  agg_scores = df.groupby(["initial_model", "refinement_model"])[y].mean().reset_index()
  baseline_scores = agg_scores[agg_scores['refinement_model'] == 'none']
  model_order_raw = (
    baseline_scores.groupby("initial_model")[y]
    .mean()
    .sort_values(ascending=False)
    .index.tolist()
  )

  agg_scores['initial_model'] = agg_scores['initial_model'].map(initial_model_mapping)
  agg_scores['refinement_model'] = agg_scores['refinement_model'].map(refinement_model_mapping)

  initial_model_order = [initial_model_mapping[model] for model in model_order_raw]
  refinement_model_order = ["None"] + [refinement_model_mapping[model] for model in model_order_raw]

  print("Initial Model Order:", initial_model_order)
  print("Model Order Raw:", model_order_raw)
  print("Refinement Model Order:", refinement_model_order)

  init_plot()
  ax = sns.barplot(data=agg_scores,
                  x="initial_model",
                  y=y,
                  hue="refinement_model",
                  order=initial_model_order,
                  hue_order = refinement_model_order,
                  width=0.875
                )

  layout_axis(ax, perfect_formalization=perfect_formalizations, rotation=False)
  annotate_patches(ax, rotation=90, y_offset=0.01, fontSize=18)
  plot_legend_above(ax, 3, title="Refinement Model")
  plt.xlabel('Initial Model', fontweight='bold')

  show(get_output_file(file))
