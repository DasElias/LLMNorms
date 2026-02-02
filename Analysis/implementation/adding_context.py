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
  df = df[df["experiment_number"].isin(["1", "2", "3"])]
  df = df[df["output_suffix"].isin(["gemini_pro_3_preview", "deepseek_v32", "kimi_k2_thinking", "gpt52", "claude_sonnet_45", "gpt_oss_120b"])]

  # rename minor_experiment for better readability
  df["experiment_number"] = df["experiment_number"].replace({
    "1": "baseline experiment",
    "2": "whole law text sent to the model (Experiment A)",
    "3": "formalization in a single chat (Experiment B)"
  })

  df = rename_output_suffixes(df)

  # Group by both output_suffix and minor_experiment and compute the mean success_score_1
  y = "success_score_3" if perfect_formalizations else "success_score_1"
  agg_scores = df.groupby(["output_suffix", "experiment_number"])[y].mean().reset_index()

  # Determine the ordering of output_suffix based on overall mean success score across minor_experiments
  ordering_by_score1_prompt4 = df[df["experiment_number"] == "baseline experiment"] \
    .groupby("output_suffix")["success_score_1"] \
    .mean() \
    .sort_values(ascending=False) \
    .index

  # Plot the results with different bars for each minor_experiment
  init_plot()
  ax = sns.barplot(data=agg_scores,
                  x="output_suffix",
                  y=y,
                  hue="experiment_number",
                  order=ordering_by_score1_prompt4,
                  hue_order=[
                    "baseline experiment",
                    "whole law text sent to the model (Experiment A)",
                    "formalization in a single chat (Experiment B)"
                  ])

  layout_axis(ax, perfect_formalization=perfect_formalizations, rotation=True)
  annotate_patches(ax, rotation=90, y_offset=0.01)
  plot_legend_above(ax, 1)
  # plt.title('Success Scores in Experiment 1 by Minor Experiment')

  show(get_output_file(file))
