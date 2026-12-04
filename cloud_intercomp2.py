import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt
from UAVision.preprocess import pops_binedges, calculate_midbin, mcda_midbin_all
import importlib.resources
import json
import matplotlib.dates as mdates

# %%
aws = pd.concat([pd.read_csv(file, encoding='unicode_escape') for file in 
                 glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\Station data\Meteorology/*[0-9].csv")])

aws["datetime"] = pd.to_datetime(aws["Read time (UTC+2)"]) - pd.Timedelta(hours=2)
aws = aws[['datetime', 'Pressure (hPa)']]
aws = aws.set_index('datetime').resample("10s").ffill().reset_index()

# %%
balloon = pd.concat([pd.read_csv(file) for file in
                           glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data\PSL/*.csv")],
                           ignore_index=True)
balloon["datetime (utc)"] = pd.to_datetime(balloon["datetime (utc)"])
balloon.rename(columns={"datetime (utc)": "datetime"}, inplace=True)
balloon.replace(-9999.9, np.nan, inplace=True)

# %%
mcda_col = [f"bin{x}_mcda (cm-3)" for x in range(1, 176)]

with open("mcda_midbin_all.txt", "r") as f:
    mcda_midbin = json.load(f)
    mcda_midbin = {k: v[81:] for (k, v) in mcda_midbin.items()}
midbin = mcda_midbin['PSL_0.15-17']
midbin = np.array(midbin)
mask = (midbin > 1.5) & (midbin < 40)
balloon['Nd2_mcda'] = balloon[mcda_col].loc[:, mask].sum(axis=1, min_count=1)

midbin = mcda_midbin['PSL_0.6-40']
midbin = np.array(midbin)
mask = (midbin > 1.5) & (midbin < 40)
balloon.loc[balloon['datetime'] > pd.Timestamp('20221003'),
            'Nd2_mcda'] = balloon.loc[balloon['datetime'] > pd.Timestamp('20221003'),
               mcda_col].loc[:, mask].sum(axis=1, min_count=1)
balloon = balloon.set_index('datetime').resample('10s').mean().reset_index()

# %%
cda = pd.concat([pd.read_csv(file) for file in 
                 glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\Station data\CDA/fidas*.csv")],
                 ignore_index=True)
cda["datetime"] = pd.to_datetime(cda["timestamp"], format="%Y%m%d%H%M%S")
cda['datetime'] = cda['datetime'] - pd.Timedelta(hours=2)
cda.replace(-9000.0, np.nan, inplace=True)
cda = cda.set_index('datetime').resample('10s').mean().reset_index()

cda = cda.merge(aws, on='datetime', how='inner')

size_bin = pd.read_csv("cda_binedges.txt", sep="\t", header=None)
size_bin = size_bin.iloc[0, :].values
cda_midbin = calculate_midbin(size_bin)
mask = (cda_midbin > 1.5) & (cda_midbin < 40)
cda_col = [f"b{x}" for x in range(1, 39)]
cda['Nd2_cda'] = cda[cda_col].loc[:, mask].sum(axis=1, min_count=1)

cda_bin_conc = cda[np.array(cda_col)[mask]].copy().to_numpy().astype(float)
lwc_perbin = cda_bin_conc * 1e6 * np.pi / 6 * (cda_midbin[mask] * 1e-6) ** 3
lwc_sum = lwc_perbin.sum(axis=1)
cda['LWC_cda'] = lwc_sum
# Calculate MVD
p_lwc_perbin = np.divide(
    lwc_perbin,
    np.array(lwc_sum)[:, np.newaxis],
    out=np.zeros_like(lwc_perbin),
    # where=np.array(lwc_sum)[:, np.newaxis] != 0,
)
cumsum_lwc_perbin = p_lwc_perbin.cumsum(axis=1)
cumsum_lwc_perbin[cda_bin_conc == 0] = np.nan
# find imin and imax, they contain the point where cumsum_lwc_perbin == 0.5
imax = np.argmax((cumsum_lwc_perbin > 0.5), axis=1)
imin = (
    cumsum_lwc_perbin.shape[1]
    - np.argmax(cumsum_lwc_perbin[:, ::-1] < 0.5, axis=1)
    - 1
)
# The MVD formula is based on this where max is first non-zero bin cumsum > 0.5 and
# min is last non-zero bin cumsum < 0.5
# (0.5 - cum_min) / (cum_max - cum_min) = (bx - bmin) / (bmax - bmin)
cum_min = cumsum_lwc_perbin[np.arange(len(cumsum_lwc_perbin)), imin]
cum_max = cumsum_lwc_perbin[np.arange(len(cumsum_lwc_perbin)), imax]
bmin = cda_midbin[mask][imin]
bmax = cda_midbin[mask][imax]
cda["MVD_cda"] = bmin + (0.5 - cum_min) / (cum_max - cum_min) * (bmax - bmin)
# Calculate ED
top = (cda_bin_conc * cda_midbin[mask]**3).sum(axis=1)
bottom = (cda_bin_conc * cda_midbin[mask]**2).sum(axis=1)
cda["ED_cda"] = np.divide(
    top, bottom, out=np.zeros_like(top), where=bottom != 0
)

# %%
df = cda.merge(balloon, on='datetime', how='inner')
df_inter = df[np.abs(df['press_bme (hPa)'] - df['Pressure (hPa)']) < 5]

# %%
fig, ax = plt.subplots()
ax.plot(df_inter["Nd2_cda"], df_inter["Nd2_mcda"], '.', alpha=0.5)
ax.plot([0, 80], [0, 80])
ax.set_xlabel('CDA Nd 1.5-40 (µm)')
ax.set_ylabel('mCDA Nd 1.5-40 (µm)')
ax.grid()
ax.set_aspect('equal', 'box')
fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp2.png",
            dpi=600, bbox_inches='tight')

# %%
fig, ax = plt.subplots(2, 1, figsize=(9, 6), constrained_layout=True, sharex=True, sharey=True)
ax[0].plot(cda['datetime'], cda['Nd2_cda'], '.', label='CDA Nd 1.5-40 (µm)', alpha=0.1)
ax[0].plot(balloon['datetime'], balloon['Nd2_mcda'], '.', label='mCDA Nd 1.5-40 (µm)', alpha=0.1)
ax[0].set_xlim([pd.Timestamp('2022-09-26'), pd.Timestamp('2022-10-06')])
ax[0].xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
ax[1].plot(df_inter['datetime'], df_inter['Nd2_cda'], '.', label='CDA Nd 1.5-40 (µm)', alpha=0.1)
ax[1].plot(df_inter['datetime'], df_inter['Nd2_mcda'], '.', label='mCDA Nd 1.5-40 (µm)', alpha=0.1)
for ax_ in ax:
    ax_.set_ylabel('Nd (cm-3)')
    ax_.grid()
    ax_.set_ylim([-10, 150])
    ax_.legend(loc='upper left')
fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp2_ts.png",
            dpi=600, bbox_inches='tight')


# %%
df_plot = df_inter.copy()
df_plot = df_plot[['datetime', 'MVD_cda', 'MVD_mcda (um)', 'ED_cda', 'ED_mcda (um)']]
df_plot.dropna(inplace=True)
fig, ax = plt.subplots(1, 2, figsize=(9, 6), constrained_layout=True)
p = ax[0].scatter(df_inter['MVD_cda'], df_inter['MVD_mcda (um)'], c=mdates.date2num(df_inter['datetime']), alpha=0.5)
cbar = fig.colorbar(p, ax=ax)
cbar.ax.yaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
ax[0].set_xlabel('CDA MVD (um)')
ax[0].set_ylabel('mCDA MVD (um)')
ax[1].scatter(df_inter['ED_cda'], df_inter['ED_mcda (um)'], c=mdates.date2num(df_inter['datetime']), alpha=0.5)
ax[1].set_xlabel('CDA ED (um)')
ax[1].set_ylabel('mCDA ED (um)')
for ax_ in ax:
    ax_.grid()
    ax_.set_aspect('equal', 'box')
    ax_.plot([0, 25], [0, 25])
# fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp.png",
#             dpi=600, bbox_inches='tight') 
# %%
df_plot = df_inter.copy()
df_plot = df_plot[['datetime', 'MVD_cda', 'MVD_mcda (um)', 'ED_cda', 'ED_mcda (um)']]
df_plot.dropna(inplace=True)
df_plot = df_plot[df_plot.datetime.between('2022-09-28', '2022-09-29')]
fig, ax = plt.subplots(1, 2, figsize=(9, 6), constrained_layout=True)
# p = ax[0].scatter(df_plot['MVD_cda'], df_plot['MVD_mcda (um)'], alpha=0.5)
p = ax[0].hist2d(df_plot['MVD_cda'], df_plot['MVD_mcda (um)'], bins=np.linspace(0, 25, 50),
                 cmin=1, cmax=70)
ax[0].set_xlabel('CDA MVD (um)')
ax[0].set_ylabel('mCDA MVD (um)')
p = ax[1].hist2d(df_plot['ED_cda'], df_plot['ED_mcda (um)'], bins=np.linspace(0, 25, 50),
                 cmin=1, cmax=70)
ax[1].set_xlabel('CDA ED (um)')
ax[1].set_ylabel('mCDA ED (um)')

fig.colorbar(p[3], ax=ax, fraction=0.02, label='Counts')
fig.suptitle('2022-09-28 to 2022-09-29')
for ax_ in ax:
    ax_.grid()
    ax_.set_aspect('equal', 'box')
    ax_.plot([0, 25], [0, 25])
fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp_20220928.png",
            dpi=600, bbox_inches='tight') 
# %%
df_plot = df_inter.copy()
df_plot = df_plot[['datetime', 'MVD_cda', 'MVD_mcda (um)', 'ED_cda', 'ED_mcda (um)']]
df_plot.dropna(inplace=True)
fig, ax = plt.subplots(2, 2, figsize=(9, 6), sharex=True, sharey='col', constrained_layout=True)
ax[0, 0].plot(df_plot['datetime'], df_plot['MVD_cda'], '.', alpha=0.5)
ax[1, 0].plot(df_plot['datetime'], df_plot['MVD_mcda (um)'], '.', alpha=0.5)

ax[0, 1].plot(df_plot['datetime'], df_plot['ED_cda'], '.', alpha=0.5)
ax[1, 1].plot(df_plot['datetime'], df_plot['ED_mcda (um)'], '.', alpha=0.5)

for ax_ in ax.flatten():
    ax_.set_ylim([0, 20])
    ax_.grid()
    ax_.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
    ax_.xaxis.set_major_locator(mdates.DayLocator(interval=3))
# %%
