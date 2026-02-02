import pandas as pd
import numpy as np
from implementation.read_file_aggregate import read_file_aggregate
from implementation.parameters import get_output_folder
from implementation.plot_utils import *

def generate_latex():
    data = read_file_aggregate() 
    df = pd.DataFrame(data)
    df_filtered = df[df['experiment_number'].isin(['1', '4'])].copy()

    def parse_models(row):
        if row['experiment_number'] == '1':
            return row['output_suffix'], None
        else:
            parts = row['output_suffix'].split('-')
            return parts[0], parts[1] if len(parts) > 1 else None

    df_filtered[['init_m_key', 'ref_m_key']] = df_filtered.apply(
        lambda x: pd.Series(parse_models(x)), axis=1
    )

    initial_scores = df_filtered[df_filtered['experiment_number'] == '1'][['rule_name', 'init_m_key', 'success_score_1']]
    initial_scores = initial_scores.rename(columns={'success_score_1': 'initial_score'})

    refined_scores = df_filtered[df_filtered['experiment_number'] == '4'][['rule_name', 'init_m_key', 'ref_m_key', 'success_score_1']]
    refined_scores = refined_scores.rename(columns={'success_score_1': 'refined_score'})

    comparison_df = pd.merge(refined_scores, initial_scores, on=['rule_name', 'init_m_key'])
    comparison_df['delta'] = comparison_df['refined_score'] - comparison_df['initial_score']

    total_snippets = len(comparison_df)
    improved_or_preserved = (comparison_df['delta'] >= 0).sum()
    percentage = (improved_or_preserved / total_snippets) * 100
    improved = (comparison_df['delta'] > 0).sum()
    print(f"In {percentage:.1f}% of law snippets, the refinement step either increased or preserved the success score (total snippets: {total_snippets}, improved: {improved}, improved or preserved: {improved_or_preserved}).")    

    stats = comparison_df.groupby(['init_m_key', 'ref_m_key']).agg(
        improved=('delta', lambda x: (x > 0).sum()),
        unchanged=('delta', lambda x: (x == 0).sum()),
        worse=('delta', lambda x: (x < 0).sum()),
        mean_delta=('delta', 'mean'),
        median_delta=('delta', 'median')
    ).reset_index()

    ref_map = {
        "kimi_k2_thinking": "Kimi-K2 Thk.",
        "gemini_pro_3_preview": "Gemini Pro 3 Prv.",
        "deepseek_v32": "DeepSeek-V3.2",
        "gpt52": "GPT-5.2",
        "gpt_oss_120b": "GPT-OSS 120B",
        "claude_sonnet_45": "Cl. Sonnet 4.5",
    }

    init_map = {
        "kimi_k2_thinking": "Kimi-K2\\\\Thinking",
        "gemini_pro_3_preview": "Gemini\\\\Pro 3\\\\Preview",
        "deepseek_v32": "DeepSeek\\\\V3.2",
        "gpt52": "GPT-5.2",
        "gpt_oss_120b": "GPT-OSS\\\\120B",
        "claude_sonnet_45": "Claude\\\\Sonnet 4.5",
    }

    initial_order = ["kimi_k2_thinking", "gemini_pro_3_preview", "deepseek_v32", "gpt52", "gpt_oss_120b", "claude_sonnet_45"]
    refinement_order = ["kimi_k2_thinking", "gemini_pro_3_preview", "deepseek_v32", "gpt52", "gpt_oss_120b", "claude_sonnet_45"]

    # we calculate the average delta for each refinement model across all initial models
    refinement_performance = (
        comparison_df.groupby('ref_m_key')['delta']
        .agg(['mean', 'std'])
        .reset_index()
        .sort_values(by='mean', ascending=False)
    )    
    print("\n--- Average Delta Success Score per Refinement Model ---")
    for _, row in refinement_performance.iterrows():
        display_name = ref_map.get(row['ref_m_key'], row['ref_m_key'])
        print(f"{display_name:<20}: {row['mean']:.4f} ± {row['std']:.4f}")
    print("--------------------------------------------------------\n")

    latex_output = [
        "\\begin{table}[htbp]",
        "\\centering",
        "\\caption{Per-snippet effect of refinement. Counts are computed over all law snippets in the evaluation set.}",
        "\\label{tab:refinement-per-snippet}",
        "\\small",
        "\\setlength{\\tabcolsep}{4pt}",
        "\\begin{tabular}{llrrrr}",
        "\\toprule",
        "\\makecell[c]{Initial \\\\ Model} & Refined Model & Improved & Unchanged & Worse & {Mean $\\Delta S(l)$} \\\\",
        "\\midrule"
    ]
    for init in initial_order:
        first_row = True
        for ref in refinement_order:
            row_data = stats[(stats['init_m_key'] == init) & (stats['ref_m_key'] == ref)]
            
            if not row_data.empty:
                s = row_data.iloc[0]
                init_name = "\\multirow{6}{*}{\\makecell[c]{" + init_map.get(init, init) + "}} " if first_row else ""
                ref_name = ref_map.get(ref, ref)
                
                line = (f"{init_name} & {ref_name} & {int(s['improved'])} & "
                        f"{int(s['unchanged'])} & {int(s['worse'])} & "
                        f"{s['mean_delta']:.3f} \\\\")
                latex_output.append(line)
                first_row = False
        latex_output.append("\\midrule")

    # remove the last midrule
    latex_output.pop()

    latex_output.append("\\bottomrule")
    latex_output.append("\\end{tabular}")
    latex_output.append("\\end{table}")

    path = get_output_folder() / "refinement_effect.tex"
    with open(path, 'w') as f:
        f.write("\n".join(latex_output))

generate_latex()