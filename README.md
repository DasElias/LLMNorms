# Toward Robust Legal Text Formalization into Defeasible Deontic Logic using LLMs

This repository contains the code, prompts, results and evaluation scripts for the experiments conducted in the paper "Toward Robust Legal Text Formalization into Defeasible Deontic Logic using LLMs".

## Content of this Repository

### Root Folder

- `append_to_evaluation_excel.py`: Script to append the results of a experiment to the `evaluation.xlsx` file.
- `areas.json`: JSON file containing all formalizations from all experiments with their evaluations in a structured format.
- `atom_analysis.xlsx`: Comparison with Dragoni et al. (Precision/Recall/F1 for atoms)
- `evaluation.xlsx`: Excel file containing the evaluation results according to the "success score" metric defined in the paper.
- `goldstandard.xml`: The gold standard formalization according to [the following repository](https://github.com/gvdgdo/DDL-NLP)
- `perform_evaluation.ps1`: PowerShell script to extract `areas.json` from `evaluation.xlsx` and generate the figures for the paper.
- `requirements.txt`: Required Python packages.
- `rule_analysis.xlsx`: Comparison with Dragoni et al. (Precision/Recall/F1 for counterpart/full correspondence identification)
- `TCP-C628_2012_May2012-Corrected-July12.pdf`: The legal document on which the experiments are based. Source: [gointernet.net.au](https://www.gointernet.net.au/documents/TCP-C628_2012_May2012-Corrected-July12.pdf)

### Analysis

In this folder, there are the figures and tables in the paper (`output_general`) and scripts to generate them (`implementation`).

### Experiment_1_Baseline

This folder contains the material for the baseline experiment in the paper. In this experiment, the models were prompted to formalize individual law snippets with only the prompt and the law snippet as input. 

The prompt can be found under `prompt.txt`. For each evaluated LLM, there is a seperate script to run the evaluation, e.g. `evaluate_deepseek_v32.py` for DeepSeek-V3.2. In the XML files, the outputs of the models are stored, while the raw returned string is contained inside the `<Generated>` elements.

### Experiment_2_ExpA

Here, the models formalized all law snippets in one single interaction. This means that the `user` message contained all the law snippets at once. 

For this experiment, there are no evaluation scripts -- because it was just a single formalization per model, it was easier to use the OpenRouter web interface to interact with the models. In all cases, reasoning was enabled and the reasoning effort parameter was set to high. Other settings were left unchanged. The raw outputs are stored in the `raw_*.xml` files. Again, the prompt can be found in the `prompt.txt` file.

Subsequently, the `transform.py` script was used to convert the raw outputs into evaluatable XML files in the same format as in the first experiment.

### Experiment_3_ExpB

This time, the formalization happened in "a single chat", meaning that the law snippets were again formalized one after another, but with access to the previous formalizations in the same chat. The prompt can be found in `prompt.txt`.

### Experiment_4_Refinement

Again, no evaluation scripts are provided as the models were interacted with via the OpenRouter web interface. To reproduce the process, take from the `Experiment_1/Experiment_1_3` folder some evaluation file, say `evaluation_deepseek_v32.xml`, and use it as input to the model along with the prompt in `prompt.txt`. The models were instructed to directly output the refined XML in the format necessary for evaluation, which is stored in the corresponding `*.xml` files in the folder.

Regarding the name of the files: The first part before the hyphen indicates the model used for the initial formalization, while the second part indicates the refinement model.

### Segmentation

This folder contains the prompt for automatically segmenting the law text (`lawtext.txt` in the root folder) into the snippets that were used as input for the formalization experiments. 

### utils

This folder contained the actual implementation of the experiments.

## Setup for Experiments and Evaluation

1. Clone this repository 
2. Create a virtual environment and install the required packages.
```bash
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Before running any experiment, create a `.env` file in the root folder with the following API keys:
```env
OPENROUTER_API_KEY=sk-or-...
OPENAI_API_KEY=sk-proj-...
ANTHROPIC_API_KEY=sk-ant-...
```
The Anthropic models were accessed via the Anthropic API itself and the OpenAI models were also accessed via their own API, while for the rest of the models, OpenRouter was used as a proxy.

In order to run an experiment, say Experiment 1.3 on DeepSeek-V3.2, stay in the root folder and execute:
```bash
python Experiment_1/evaluate_deepseek_v32.py
```
