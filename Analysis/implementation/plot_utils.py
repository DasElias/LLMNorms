import matplotlib.pyplot as plt
import argparse
from enum import Enum, auto

def rename_output_suffixes(df):
  mapping = {
    'gpt52': 'GPT-5.2',
    'gemini_pro_3_preview': 'Gemini Pro 3\nPreview',
    'deepseek_v32': 'DeepSeek-V3.2',
    'kimi_k2_thinking': 'Kimi-K2\nThinking',
    'claude_sonnet_45': 'Claude Sonnet\n4.5',
    'gpt_oss_120b': 'GPT-OSS\n120B',
    'llama_4_maverick': 'Llama 4\nMaverick',
    'mistral_3_large': 'Mistral 3\nLarge'
  }
  df['output_suffix'] = df['output_suffix'].replace(mapping)

  return df

def rename_refinement_models(df):
  mapping = {
    'gpt52': 'GPT-5.2',
    'gemini_pro_3_preview': 'Gemini Pro 3 Preview',
    'deepseek_v32': 'DeepSeek-V3.2',
    'kimi_k2_thinking': 'Kimi-K2 Thinking',
    'claude_sonnet_45': 'Claude Sonnet 4.5',
    'gpt_oss_120b': 'GPT-OSS 120B',
    'llama_4_maverick': 'Llama 4 Maverick',
    'mistral_3_large': 'Mistral 3 Large'
  }
  df['initial_model'] = df['initial_model'].replace(mapping)
  df['refinement_model'] = df['refinement_model'].replace(mapping)

  return df

def truncate_long_output_suffixes(df):
  mapping = {
    # 'gpt52': 'GPT 5.2',
  }
  df['output_suffix'] = df['output_suffix'].replace(mapping)
  return df

def init_plot(small=False, ultra_small=False,big=False):
  plt.rcParams.update({'font.size': 20})

  y_size = 6.75
  if small:
    y_size = 5.95
  elif ultra_small:
    y_size = 5.5
  elif big:
    y_size = 7

  plt.figure(figsize=(15, y_size))

class AxisLayout(Enum):
  DEFAULT = auto()

def layout_axis(ax, perfect_formalization, rotation=True, axis_layout=AxisLayout.DEFAULT):
  plt.xlabel('')

  if perfect_formalization:
    plt.ylabel(R'Overall Success Score $S^{*}(\mathcal{L})$')
  else:
    plt.ylabel(R'Overall Success Score $S(\mathcal{L})$')

  plt.ylim(0, 1)

  width = 0.8

  if rotation:
    plt.xticks(rotation=90)
    for label in ax.get_xticklabels():
      label.set_va('top')
      label.set_ha('center')
      label.set_ma('right')

  ax.set_position([0.1, 0.125, width, 0.75])

def annotate_patches(ax, rotation=0, y_offset=0):
  for p in ax.patches:
    if p.get_height() > 0:
      ax.annotate(f'{p.get_height():.2f}', 
                  (p.get_x() + p.get_width() / 2, p.get_height() + y_offset), 
                  ha='center', va='bottom', rotation=rotation)

def show(filename_output):
  parser = argparse.ArgumentParser(description="Plot the results of the evaluation.")
  parser.add_argument("--nowindow", action="store_true", help="If this parameter is supplied, no window will be opened, only the file will be saved.")
  args = parser.parse_args()

  plt.savefig(filename_output, dpi=300, bbox_inches="tight")
  if not args.nowindow:
    plt.show()

def hide_legend(ax):
  ax.legend_.remove()

def plot_legend_above(ax, ncols, top_anchor=1.025, title=None):
  leg = ax.legend(
    title=title,
    ncol=ncols,
    shadow=True,
    fancybox=True,
    loc='lower center',
    bbox_to_anchor=(0.5, top_anchor)
  )
  leg.get_title().set_fontweight('bold')