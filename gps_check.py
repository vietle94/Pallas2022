import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import glob

# %%
files = glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\balloon_logs/*.csv")

# %%
result = {}
for file in files:
    df = pd.read_csv(file, encoding="UTF-16 LE")
    df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
    result[df.datetime.values[0]] = df.Alt.max() - 276
# %%
df.Alt.max()