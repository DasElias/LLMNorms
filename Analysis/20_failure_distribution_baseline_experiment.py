from implementation.read_file_aggregate import read_file_aggregate
from implementation.parameters import get_output_folder
from implementation.plot_utils import *
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
import pandas as pd

def evaluate(columns=None):
    # 1. Read and preprocess data
    data = read_file_aggregate() 
    df = pd.DataFrame(data)
    df = truncate_long_output_suffixes(df)

    if columns is not None:
        df = df[df["experiment_string"].isin(columns)]
    
    # 2. Explode and Normalize
    df_exploded = df.explode('rules').reset_index(drop=True)
    rules_data = pd.json_normalize(df_exploded['rules'])
    
    columns_to_check = [
        'syntactically_correct',                # Q2
        'rule_makes_semantically_sense',        # Q3
        'correct_deontic_modalities_negation',  # Q4
        'precondition_appropriate',             # Q5
        'meaningful_reused_atom_names'          # Q6
    ]

    processed_df = pd.concat([df_exploded['experiment_string'], rules_data[columns_to_check]], axis=1)

    # 3. Find first failure
    all_passed = processed_df[columns_to_check].all(axis=1)
    processed_df['first_failure'] = processed_df[columns_to_check].idxmin(axis=1)
    processed_df.loc[all_passed, 'first_failure'] = 'all_passed'

    # 4. Create the Summary Table
    summary = pd.crosstab(processed_df['experiment_string'], processed_df['first_failure'])
    col_order = columns_to_check + ['all_passed']
    summary = summary.reindex(columns=col_order).fillna(0).astype(int)
    summary['Total'] = summary.sum(axis=1)

    if columns is not None:
        summary = summary.reindex(index=columns).fillna(0).astype(int)

    def get_group(s):
        return s.split(":")[0] if ":" in s else "Other"

    summary['group'] = [get_group(idx) for idx in summary.index]

    # 6. Generate LaTeX with Interleaved Percentages
    # Total columns: 1 (Name) + 6 pairs (Q2-Q6, Pass) + 1 (Total) = 14 columns
    latex_str = [
        "\\begin{table}[H]",
        "    \\centering",
        "    \\caption{Schema for failure-mode distribution along Q2--Q6 (first failing criterion per rule). \\textit{N} denotes the total number of evaluated generated rules across all law snippets.}",
        "    \\footnotesize",
        "    \\begin{threeparttable}",
        "    \\begin{tabular}{l *{6}{r@{\\hspace{1.5ex}}r} r}",
        "        \\toprule",
        "        Experiment / & \\multicolumn{2}{c}{Q2} & \\multicolumn{2}{c}{Q3} & \\multicolumn{2}{c}{Q4} & \\multicolumn{2}{c}{Q5} & \\multicolumn{2}{c}{Q6} & \\multicolumn{2}{c}{All Pass} & Total \\\\",
        "        \\cmidrule(lr){2-3} \\cmidrule(lr){4-5} \\cmidrule(lr){6-7} \\cmidrule(lr){8-9} \\cmidrule(lr){10-11} \\cmidrule(lr){12-13}",
        "        Model & \\makecell[c]{$N$} & \\makecell[c]{\\%} &\\makecell[c]{$N$} & \\makecell[c]{\\%} & \\makecell[c]{$N$} & \\makecell[c]{\\%} & \\makecell[c]{$N$} & \\makecell[c]{\\%} & \\makecell[c]{$N$} & \\makecell[c]{\\%} & \\makecell[c]{$N$} & \\makecell[c]{\\%} & \\\\",
        "        \\midrule"
    ]

    unique_groups = summary['group'].unique()
    
    for group in unique_groups:
        group_df = summary[summary['group'] == group]
        
        # --- FIX 1: Group Total Percentages ---
        group_counts = group_df.drop(columns=['group']).sum()
        g_total = group_counts['Total']
        
        g_row_parts = []
        for col in col_order:
            val = group_counts[col]
            pct = (val / g_total * 100) if g_total > 0 else 0
            g_row_parts.append(f"\\textbf{{{val}}} & \\textbf{{{pct:.1f}\\%}}")
        
        clean_group = group.replace("_", "\\_")
        latex_str.append(f"        \\textbf{{{clean_group}}} & " + " & ".join(g_row_parts) + f" & \\textbf{{{g_total}}} \\\\")

        # Individual model rows
        for model_name, row in group_df.iterrows():
            display_name = model_name.split(": ")[1] if ": " in model_name else model_name
            transformations = {
                "kimi_k2_thinking": "Kimi-K2 Thk.",
                "gemini_pro_3_preview": "Gemini Pro 3 Prv.",
                "deepseek_v32": "Deepseek-V3.2",
                "gpt_oss_120b": "GPT-OSS 120B",
                "gpt52": "GPT-5.2",
                "claude_sonnet_45": "Cl. Sonnet 4.5",
                "llama_4_maverick": "Llama 4 Mav.",
                "mistral_3_large": "Mistral 3 Lrg.",
                "gpt52-claude_sonnet_45": "GPT-5.2",
                "kimi_k2_thinking-claude_sonnet_45": "Kimi-K2 Thk.",
                "gemini_pro_3_preview-claude_sonnet_45": "Gemini Pro 3 Prv.",
                "deepseek_v32-claude_sonnet_45": "Deepseek-V3.2",
            }
            display_name = transformations.get(display_name, display_name)

            # --- FIX 2: Individual Row Interleaving ---
            m_total = row['Total']
            m_row_parts = []
            for col in col_order:
                val = row[col]
                pct = (val / m_total * 100) if m_total > 0 else 0
                m_row_parts.append(f"{val} & {pct:.1f}\\%")
            
            row_vals = " & ".join(m_row_parts)
            latex_str.append(f"        \\quad {display_name} & {row_vals} & {m_total} \\\\")
      
        latex_str.append("        \\midrule")

    if latex_str[-1] == "        \\midrule": latex_str.pop()
  
    latex_str.extend([
        "        \\bottomrule",
        "    \\end{tabular}",
        "    \\begin{tablenotes}[flushleft]",
        "    \\footnotesize",
        "    \\item Note: Due to short-circuiting, a rule counted under Q$i$ did not undergo checks Q$j$ for $j>i$.",
        "    \\end{tablenotes}",
        "    \\end{threeparttable}",
        "    \\label{tab:failure-modes}",
        "\\end{table}"
    ])

    final_latex = "\n".join(latex_str)
    
    path = get_output_folder() / "failure_distribution.tex"
    with open(path, 'w') as f:
        f.write(final_latex)

evaluate(columns=[
    "Experiment 1.3: kimi_k2_thinking",
    "Experiment 1.3: gemini_pro_3_preview",
    "Experiment 1.3: deepseek_v32",
    "Experiment 1.3: gpt_oss_120b",
    "Experiment 1.3: gpt52",
    "Experiment 1.3: claude_sonnet_45",
    "Experiment 1.3: llama_4_maverick",
    "Experiment 1.3: mistral_3_large",
    "Experiment 2.1: kimi_k2_thinking",
    "Experiment 2.1: gemini_pro_3_preview",
    "Experiment 2.1: deepseek_v32",
    "Experiment 2.1: gpt_oss_120b",
    "Experiment 2.1: gpt52",
    "Experiment 2.1: claude_sonnet_45",
    "Experiment 5.1: kimi_k2_thinking",
    "Experiment 5.1: gemini_pro_3_preview",
    "Experiment 5.1: deepseek_v32",
    "Experiment 5.1: gpt_oss_120b",
    "Experiment 5.1: gpt52",
    "Experiment 5.1: claude_sonnet_45",
    "Experiment 4.2: kimi_k2_thinking-claude_sonnet_45",
    "Experiment 4.2: gemini_pro_3_preview-claude_sonnet_45",
    "Experiment 4.2: deepseek_v32-claude_sonnet_45",
    "Experiment 4.2: gpt52-claude_sonnet_45",
  ]
)