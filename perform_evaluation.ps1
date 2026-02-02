# prepare data for analysis
python "prepare_evaluation_for_analysis.py"

# recreate output folder
Remove-Item -Recurse -Force "Analysis\output_general"
New-Item -ItemType Directory -Path "Analysis\output_general"

# plot all charts
$pythonScripts = @(
    "Analysis\01_evaluate_final_prompt.py",
    "Analysis\04_refinement_model.py",
    "Analysis\10_adding_context.py",
    "Analysis\20_failure_distribution.py",
    "Analysis\30_refinement_effect.py"
)

# call all python scripts
foreach ($script in $pythonScripts) {
  python $script --nowindow
}
