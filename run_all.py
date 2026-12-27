import subprocess
import sys
from pathlib import Path

src = Path(__file__).parent / "src"
for script in ["01_clean_data.py", "02_run_sql.py", "03_eda_charts.py", "04_churn_analysis.py"]:
    print(f"\n>>> {script}", flush=True)
    subprocess.run([sys.executable, str(src / script)], check=True)
