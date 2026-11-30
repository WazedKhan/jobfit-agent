from pathlib import Path

# Repo root, resolved from this file so it works from any working directory.
# Keep this file at the repo root, or the parent count below is wrong.
BASE_DIR = Path(__file__).resolve().parent

PROMPTS_DIR = BASE_DIR / "prompts"
RUNS_DIR = BASE_DIR / "runs"
JOB_FILE = BASE_DIR / "job.txt"
