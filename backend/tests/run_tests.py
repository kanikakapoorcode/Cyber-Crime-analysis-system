
import os, subprocess, sys
from pathlib import Path
from sqlalchemy import create_engine, text

BASE = Path(__file__).resolve().parents[1]
ETL = BASE / "etl" / "load_demo_data.py"
ML = BASE / "ml" / "train_hotspot.py"
from config import DATABASE_URL

def run_py(path, *args):
    cmd = [sys.executable, str(path), *args]
    return subprocess.run(cmd, capture_output=True, text=True, check=True)

def main():
    # 1) ETL load
    out1 = run_py(ETL)
    print("ETL Output:\n", out1.stdout)
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT count(*) FROM crimes"))
        n_crimes = result.fetchone()[0]
        print("Crimes loaded:", n_crimes)
        assert n_crimes >= 1000, "Insufficient crimes loaded"

    # 2) Train model
    out2 = run_py(ML, "train")
    print("ML Train Output:\n", out2.stdout)
    model_path = BASE / "ml" / "model.pkl"
    assert model_path.exists(), "Model not saved!"

    # 3) Forecast
    out3 = run_py(ML, "forecast")
    print("Forecast Output:\n", out3.stdout)

    # 4) Verify forecasts inserted
    with engine.connect() as conn:
        result = conn.execute(text("SELECT count(*) FROM forecasts"))
        n_fc = result.fetchone()[0]
        print("Forecast rows:", n_fc)
        assert n_fc > 0, "No forecasts inserted!"

    print("\nALL TESTS PASSED ✅")

if __name__ == "__main__":
    main()
