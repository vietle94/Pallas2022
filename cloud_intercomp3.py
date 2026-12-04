import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt
from UAVision.mcda.preprocess import mcda_midbin_all
from UAVision.pops.preprocess import pops_binedges
from UAVision.utils import calculate_midbin
import json
import matplotlib.dates as mdates

# %%
aws = pd.concat([pd.read_csv(file, encoding='unicode_escape') for file in 
                 glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\Station data\Meteorology/*[0-9].csv")])

aws["datetime"] = pd.to_datetime(aws["Read time (UTC+2)"]) - pd.Timedelta(hours=2)
aws = aws[['datetime', 'Pressure (hPa)', 'Wind speed (m/s)', 'Wind dir (deg)']]
aws = aws.set_index('datetime').resample("10s").ffill().reset_index()

# %%
balloon = pd.concat([pd.read_csv(file) for file in
                           glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data\*.csv")],
                           ignore_index=True)
balloon["datetime (utc)"] = pd.to_datetime(balloon["datetime (utc)"])
balloon.rename(columns={"datetime (utc)": "datetime"}, inplace=True)
balloon.replace(-9999.9, np.nan, inplace=True)
# balloon = balloon[balloon['datetime'] > pd.Timestamp('2022-10-02')]
balloon = balloon[np.abs(balloon['height_bme (m)']-290) < 50]

# %%
# mcda_col = [f"bin{x}_mcda (cm-3)" for x in range(1, 176)]

# with open("mcda_midbin_all.txt", "r") as f:
#     mcda_midbin = json.load(f)
#     mcda_midbin = {k: v[81:] for (k, v) in mcda_midbin.items()}

# midbin = mcda_midbin['water_0.15-17']
# midbin = np.array(midbin)
# mask = (midbin > 1.5) & (midbin < 40)
# balloon['Nd2_mcda'] = balloon[mcda_col].loc[:, mask].sum(axis=1, min_count=1)

# midbin = mcda_midbin['water_0.6-40']
# midbin = np.array(midbin)
# mask = (midbin > 1.5) & (midbin < 40)
# balloon.loc[balloon['datetime'] > pd.Timestamp('20221002'),
#             'Nd2_mcda'] = balloon.loc[balloon['datetime'] > pd.Timestamp('20221002'),
#                mcda_col].loc[:, mask].sum(axis=1, min_count=1)
# balloon = balloon.set_index('datetime').resample('10s').mean().reset_index()

# %%
cda = pd.concat([pd.read_csv(file) for file in 
                 glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\Station data\CDA/fidas*.csv")],
                 ignore_index=True)
cda["datetime"] = pd.to_datetime(cda["timestamp"], format="%Y%m%d%H%M%S")
cda['datetime'] = cda['datetime'] - pd.Timedelta(hours=2)
cda.replace(-9000.0, np.nan, inplace=True)
cda = cda.set_index('datetime').resample('10s').mean().reset_index()

cda = cda.merge(aws, on='datetime', how='inner')

# %%
cda_midbin =  np.array([0.21997828, 0.287496191, 0.365464522, 0.455499787, 0.559471223, 0.679534939, 0.818184011, 
              0.978291734, 1.163182208, 1.376691806, 1.623246589, 1.907964758, 2.236752281, 2.616430391, 3.054874469, 
              3.561182528, 4.145857356, 4.821029634, 5.600708392, 6.501065596, 7.540779951, 8.741426223, 10.12791011, 
              11.72899645, 13.57790346, 15.71298578, 18.17854044, 21.02572213, 24.31359281, 28.11036708, 32.49481469, 
              37.55789528, 43.40464583, 50.15637773, 57.95314709, 66.95671913, 77.35388089, 89.36033906])

# mask = (cda_midbin > 1.5) & (cda_midbin < 90)
mask = cda_midbin >  0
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
df_inter = df

# %%
fig, ax = plt.subplots()
ax.plot(df_inter["Nd2_cda"], df_inter["Nd_mcda (cm-3)"], '.', alpha=0.5)
ax.plot([0, 80], [0, 80])
ax.set_xlabel('CDA Nd 1.5-40 (µm)')
ax.set_ylabel('mCDA Nd 1.5-40 (µm)')
ax.grid()
ax.set_aspect('equal', 'box')
# fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp3-only0.6-40.png",
#             dpi=600, bbox_inches='tight')

# %%
fig, ax = plt.subplots(2, 1, figsize=(9, 6), constrained_layout=True, sharex=True, sharey=True)
ax[0].plot(cda['datetime'], cda['Nd2_cda'], '.', label='CDA Nd 1.5-40 (µm)', alpha=0.1)
ax[0].plot(balloon['datetime'], balloon['Nd_mcda (cm-3)'], '.', label='mCDA Nd 1.5-40 (µm)', alpha=0.1)
ax[0].set_xlim([pd.Timestamp('2022-09-26'), pd.Timestamp('2022-10-06')])
ax[0].xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
ax[1].plot(df_inter['datetime'], df_inter['Nd2_cda'], '.', label='CDA Nd 1.5-40 (µm)', alpha=0.1)
ax[1].plot(df_inter['datetime'], df_inter['Nd_mcda (cm-3)'], '.', label='mCDA Nd 1.5-40 (µm)', alpha=0.1)
for ax_ in ax:
    ax_.set_ylabel('Nd (cm-3)')
    ax_.grid()
    ax_.set_ylim([-10, 150])
    ax_.legend(loc='upper left')
# fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp3_ts-only0.6-40.png",
#             dpi=600, bbox_inches='tight')

# %%
fig, ax = plt.subplots(3, 1, figsize=(9, 6), constrained_layout=True, sharex=True)
ax[0].plot(df_inter['datetime'], df_inter['Nd2_cda'], '.', label='CDA Nd 1.5-40 (µm)', alpha=0.1)
ax[0].plot(df_inter['datetime'], df_inter['Nd2_mcda'], '.', label='mCDA Nd 1.5-40 (µm)', alpha=0.1)
ax[1].plot(df_inter['datetime'], df_inter['Wind dir (deg)'], '.', label='wind dir', alpha=0.1)
ax[2].plot(df_inter['datetime'], df_inter['Wind speed (m/s)'], '.', label='wind speed', alpha=0.1)
ax[0].set_ylabel('Nd (cm-3)')
ax[1].set_ylabel('Wind dir (deg)')
ax[2].set_ylabel('Wind speed (m/s)')
ax[0].set_xlim([pd.Timestamp('2022-10-02'), pd.Timestamp('2022-10-06')])
for ax_ in ax:
    ax_.grid()
    ax_.legend(loc='upper left')
fig.savefig(r"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer/CDA_mCDA_intercomp3_ts-only0.6-40_wind.png",
        dpi=600, bbox_inches='tight')
# %%
