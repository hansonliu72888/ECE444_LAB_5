import time
import requests
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE_URL = "http://444-env-env.eba-py8w7xm2.us-east-2.elasticbeanstalk.com/predict" 
N_CALLS = 100
OUT_DIR = Path("results")
OUT_DIR.mkdir(exist_ok=True)

TESTS = {
    "fake_1": "Breaking! Aliens invade Toronto!",
    "fake_2": "Canadian singer admits immortality serum works after hidden trials.",
    "real_1": "City of Toronto announces expansion of bike lanes and pedestrian-friendly streets.",
    "real_2": "Toronto Raptors clinch a playoff berth after road win."
}

all_rows = []

for name, text in TESTS.items():
    print(f"Running {name}…")
    for i in range(1, N_CALLS + 1):
        start = time.time()
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(start)) 
        try:
            r = requests.post(BASE_URL, json={"message": text}, timeout=15)
            latency = (time.time() - start) * 1000
            label = r.json().get("label") if r.status_code == 200 else None
            all_rows.append({
                "case": name,
                "iter": i,
                "latency_ms": round(latency, 2),
                "label": label,
                "status": r.status_code,
                "timestamp_start_iso": timestamp 
            })
        except Exception:
            latency = (time.time() - start) * 1000
            all_rows.append({
                "case": name,
                "iter": i,
                "latency_ms": round(latency, 2),
                "label": None,
                "status": -1,
                "timestamp_start_iso": timestamp  
            })

df = pd.DataFrame(all_rows)
df.to_csv(OUT_DIR / "latency_all_cases.csv", index=False)

ok = df[df["status"] == 200]
if not ok.empty:
    ok.boxplot(column="latency_ms", by="case", grid=False)
    plt.title("API Latency per Test Case (ms)")
    plt.suptitle("")
    plt.xlabel("Test Case")
    plt.ylabel("Latency (ms)")
    plt.tight_layout()
    plt.savefig(OUT_DIR / "latency_boxplot.png", dpi=300)

    avgs = ok.groupby("case")["latency_ms"].mean().round(2)
    with open(OUT_DIR / "latency_averages.txt", "w") as f:
        for k, v in avgs.items():
            f.write(f"{k}: {v} ms\n")

print("Done. Results in 'results/' folder.")
