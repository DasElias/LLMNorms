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
  df = df[df["major_experiment"] == "1"]
  df = df[df["minor_experiment"].isin(["3"])]

  df = rename_output_suffixes(df)

  # Group by both output_suffix and minor_experiment and compute the mean success_score_1
  y = "success_score_1" if not perfect_formalizations else "success_score_3"
  agg_scores = df.groupby(["output_suffix", "minor_experiment"])[y].mean().reset_index()
  ordering = df.groupby("output_suffix")["success_score_1"].mean().sort_values(ascending=False).index

  # Plot the results with different bars for each minor_experiment
  init_plot()
  ax = sns.barplot(data=agg_scores,
                  x="output_suffix",
                  y=y,
                  hue="minor_experiment",
                  order=ordering)

  layout_axis(ax, perfect_formalization=perfect_formalizations, rotation=True)
  annotate_patches(ax)
  hide_legend(ax)
  # plt.title('Success Scores in Experiment 1 by Minor Experiment')

  show(get_output_file(file))
