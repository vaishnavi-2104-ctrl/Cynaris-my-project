"""Run dataset generation + model training, capture output to file."""
import subprocess, sys, os

project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
python = os.path.join(project_dir, "venv", "Scripts", "python.exe")
out_file = os.path.join(os.path.dirname(__file__), "training_output.txt")

# Step 1: generate dataset
r1 = subprocess.run([python, "shopsmart/generate_dataset.py"],
                    capture_output=True, text=True, cwd=project_dir)
# Step 2: train model
r2 = subprocess.run([python, "shopsmart/classifier.py"],
                    capture_output=True, text=True, cwd=project_dir)

output = "=== DATASET GENERATION ===\n" + r1.stdout + r1.stderr
output += "\n=== MODEL TRAINING ===\n" + r2.stdout + r2.stderr

with open(out_file, "w", encoding="utf-8") as f:
    f.write(output)

print("Done. Return codes:", r1.returncode, r2.returncode)
print("Output written to:", out_file)
