from implementation.read_file_aggregate import read_file_aggregate
from implementation.parameters import get_output_file
from implementation.plot_utils import *
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def show_diagram(file, perfect_formalizations):
  # Read and preprocess data
  data = read_file_aggregate()
  df = pd.DataFrame(data)
  df = truncate_long_output_suffixes(df)

  # Filter for the desired major_experiment
  df = df[df["experiment"].isin(["1.3", "4.2"])]

  df[['initial_model', 'refinement_model']] = df['output_suffix'].str.split('-', n=1, expand=True)
  df = df[df['initial_model'].isin(["deepseek_v32", "gemini_pro_3_preview", "gpt52", "kimi_k2_thinking"])]
  df['refinement_model'] = (
    df['refinement_model']
    .fillna('none')          # handles NaN (no '-' present)
    .replace('', 'none')     # handles empty strings
  )

  df = rename_refinement_models(df)

  # Group by both output_suffix and minor_experiment and compute the mean success_score_1
  y = "success_score_1" if not perfect_formalizations else "success_score_3"
  agg_scores = df.groupby(["initial_model", "refinement_model", "experiment"])[y].mean().reset_index()
  baseline_scores = agg_scores[agg_scores['refinement_model'] == 'none']
  model_order = (
    baseline_scores.groupby("initial_model")[y]
    .mean()
    .sort_values(ascending=False)
    .index.tolist()
  )

  # Plot the results with different bars for each minor_experiment
  init_plot()
  ax = sns.barplot(data=agg_scores,
                  x="initial_model",
                  y=y,
                  hue="refinement_model",
                  order=model_order
                )

  layout_axis(ax, perfect_formalization=perfect_formalizations, rotation=False)
  annotate_patches(ax, rotation=90, y_offset=0.01)
  plot_legend_above(ax, 3, title="Refinement Model")
  plt.xlabel('Initial Model', fontweight='bold')

  show(get_output_file(file))
