import pandas as pd
import inspect

from context_study.datasets.calibrated import CalibratedSample

df = pd.read_csv("results/latest/samples.csv")

print(
    df["error"].value_counts()
)