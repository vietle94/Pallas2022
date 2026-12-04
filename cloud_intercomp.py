import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt
from UAVision.preprocess import pops_binedges, calculate_midbin, mcda_midbin_all
import importlib.resources
import json
import matplotlib.dates as mdates

# %%
station_cloud = pd.concat([pd.read_csv(file, encoding='unicode_escape') for file in
                           glob.glob(r"C:\Users\le\Downloads\15045295\FMI.CDA.b1*.csv")],
                           ignore_index=True)


# %%
station_cloud["year"] = station_cloud["year"].astype(str)
station_cloud["month"] = station_cloud["month"].astype(str).str.zfill(2)
station_cloud["day"] = station_cloud["day"].astype(str).str.zfill(2)
station_cloud["hour"] = station_cloud["hour"].astype(str)
station_cloud["min"] = station_cloud["min"].astype(str)
station_cloud["datetime"] = pd.to_datetime(
    station_cloud["year"] + "-" + station_cloud["month"] + "-" + station_cloud["day"] + " " + station_cloud["hour"] + ':' + station_cloud["min"],
)

# %%
balloon = pd.concat([pd.read_csv(file) for file in
                           glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data\Ready/*.csv")],
                           ignore_index=True)
balloon["datetime (utc)"] = pd.to_datetime(balloon["datetime (utc)"])
balloon.rename(columns={"datetime (utc)": "datetime"}, inplace=True)
balloon.replace(-9999.9, np.nan, inplace=True)
balloon = balloon.set_index('datetime').resample('1min').mean().reset_index()

# %%
df = station_cloud.merge(balloon, on='datetime', how='inner')
df_inter = df[np.abs(df['press_bme (hPa)'] - df['Pressure (hPa)']) < 5]

# %%
fig, ax = plt.subplots(1, 3, figsize=(9, 6), constrained_layout=True)

ax[0].plot(df_inter['number concentration (cm-3)'], df_inter['Nd_mcda (cm-3)'], '.')
ax[0].plot([0, 40], [0, 40])
ax[0].set_xlabel('CDA Nd (cm-3)')
ax[0].set_ylabel('mCDA Nd (cm-3)')

ax[1].plot(df_inter['median volume diameter (µm)'], df_inter['MVD_mcda (um)'], '.')
ax[1].plot([0, 20], [0, 20])
ax[1].set_xlabel('CDA MVD (µm)')
ax[1].set_ylabel('mCDA MVD (µm)')

ax[2].plot(df_inter['effective diameter (µm)'], df_inter['ED_mcda (um)'], '.')
ax[2].plot([0, 20], [0, 20])
ax[2].set_xlabel('CDA ED (µm)')
ax[2].set_ylabel('mCDA ED (µm)')
for ax_ in ax:
    ax_.grid()
    ax_.set_aspect('equal', 'box')
fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp.png",
            dpi=600, bbox_inches='tight')