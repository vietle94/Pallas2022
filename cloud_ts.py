import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt
import json
from matplotlib.colors import LogNorm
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
balloon = balloon[np.abs(balloon['height_bme (m)']-290) < 40]

# %%
cda = pd.read_csv(r"C:\Users\le\Desktop\Pallas2022\FMI.CDA.b1.20221001.csv", encoding='unicode_escape')
cda['datetime'] = pd.to_datetime(cda['year'].astype(str) + cda['month'].astype(str).str.zfill(2) + cda['day'].astype(str).str.zfill(2) +
                             cda['hour'].astype(str).str.zfill(2) + cda['min'].astype(str).str.zfill(2), format="%Y%m%d%H%M")
cda.replace(-9999.9, np.nan, inplace=True)

cda2 = pd.read_csv(r"C:\Users\le\Desktop\Pallas2022\FMI.CDA.b1.20220914.csv", encoding='unicode_escape')
cda2['datetime'] = pd.to_datetime(cda2['year'].astype(str) + cda2['month'].astype(str).str.zfill(2) + cda2['day'].astype(str).str.zfill(2) +
                             cda2['hour'].astype(str).str.zfill(2) + cda2['min'].astype(str).str.zfill(2), format="%Y%m%d%H%M")
cda2.replace(-999.9, np.nan, inplace=True)

cda = pd.concat([cda, cda2], ignore_index=True)
# %%
df_inter = balloon.merge(aws, on='datetime', how='inner')

# %%
fig, ax = plt.subplots(3, 1, figsize=(9, 6), constrained_layout=True, sharex=True)
ax[0].plot(cda['datetime'], cda['effective diameter (µm)'], '.', label='effective diameter (µm)', alpha=0.1)
ax[0].plot(df_inter['datetime'], df_inter['ED_mcda (um)'], '.', label='mCDA')
ax[1].plot(df_inter['datetime'], df_inter['Wind dir (deg)'], '.', label='wind dir', alpha=0.1)
ax[2].plot(df_inter['datetime'], df_inter['Wind speed (m/s)'], '.', label='wind speed', alpha=0.1)
ax[0].set_ylabel('ED (µm)')
ax[1].set_ylabel('Wind dir (deg)')
ax[2].set_ylabel('Wind speed (m/s)')
ax[0].set_xlim([pd.Timestamp('2022-09-25'), pd.Timestamp('2022-10-10')])
for ax_ in ax:
    ax_.grid()
    ax_.legend(loc='upper left')
# %%
test = pd.read_csv(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data/FMI.TBS.b1.20221004.0637.csv")

# %%
test['datetime (utc)'] = pd.to_datetime(test['datetime (utc)'])
test.replace(-9999.9, np.nan, inplace=True)
# test = test[np.abs(test['height_bme (m)']-290) < 10]
# %%
cda_case = cda[(cda['datetime'] > pd.Timestamp('2022-10-04 06:00')) & (cda['datetime'] < pd.Timestamp('2022-10-04 16:00'))]
with open('mcda_midbin_all.txt', 'r') as file: 
    mcda_midbin_all = json.loads(file.read())
size = 'water_0.6-40'
cda_midbin = np.array(mcda_midbin_all[size], dtype=float)
cda_midbin = cda_midbin[81:]
fig, ax = plt.subplots(3, 1, figsize=(9, 6), constrained_layout=True, sharex=True)
grp_avg = test.set_index('datetime (utc)').resample('5min').mean().reset_index()
p = ax[0].pcolormesh(grp_avg['datetime (utc)'],
                            cda_midbin,
                            grp_avg[[x for x in test.columns if '_mcda (dN/dlogDp)' in x]].T,
                            norm=LogNorm(vmax=10, vmin=0.01),
                            cmap='jet')
ax[0].set_yscale('log')
ax[0].set_ylabel(r'Size ($\mu m$)')
cbar = fig.colorbar(p, ax=ax[0])
cbar.ax.set_ylabel(r'dN/dlogDp ($cm^{-3}$)', rotation=90)
ax[1].plot(test['datetime (utc)'], test['ED_mcda (um)'], '.', label='Balloon mCDA')
ax[1].plot(cda_case['datetime'], cda_case['effective diameter (µm)'], '.', label='Station CDA')
ax[1].legend()
ax[1].set_ylim(0, 30)
ax[1].set_ylabel('ED (µm)')
ax[2].plot(test['datetime (utc)'], test['height_bme (m)'], '.')
ax[2].set_ylabel('Height a.g.l (m)')
ax[0].xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m-%d\n%H:%M'))
for ax_ in ax:
    ax_.grid()
fig.savefig(r'C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer\Review_resources\cloud_case_20221004.png',
            dpi=600, bbox_inches='tight')

# %%
test = pd.read_csv(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data/FMI.TBS.b1.20221002.1015.csv")

# %%
test['datetime (utc)'] = pd.to_datetime(test['datetime (utc)'])
test.replace(-9999.9, np.nan, inplace=True)
# test = test[np.abs(test['height_bme (m)']-290) < 10]
# %%
cda_case = cda[(cda['datetime'] > pd.Timestamp('2022-10-02 10:00')) & (cda['datetime'] < pd.Timestamp('2022-10-02 15:00'))]
with open('mcda_midbin_all.txt', 'r') as file: 
    mcda_midbin_all = json.loads(file.read())
size = 'water_0.6-40'
cda_midbin = np.array(mcda_midbin_all[size], dtype=float)
cda_midbin = cda_midbin[81:]
fig, ax = plt.subplots(3, 1, figsize=(9, 6), constrained_layout=True, sharex=True)
grp_avg = test.set_index('datetime (utc)').resample('5min').mean().reset_index()
p = ax[0].pcolormesh(grp_avg['datetime (utc)'],
                            cda_midbin,
                            grp_avg[[x for x in test.columns if '_mcda (dN/dlogDp)' in x]].T,
                            norm=LogNorm(vmax=10, vmin=0.01),
                            cmap='jet')
ax[0].set_yscale('log')
ax[0].set_ylabel(r'Size ($\mu m$)')
cbar = fig.colorbar(p, ax=ax[0])
cbar.ax.set_ylabel(r'dN/dlogDp ($cm^{-3}$)', rotation=90)
ax[1].plot(test['datetime (utc)'], test['ED_mcda (um)'], '.', label='Balloon mCDA')
ax[1].plot(cda_case['datetime'], cda_case['effective diameter (µm)'], '.', label='Station CDA')
ax[1].legend()
ax[1].set_ylim(0, 30)
ax[1].set_ylabel('ED (µm)')
ax[2].plot(test['datetime (utc)'], test['height_bme (m)'], '.')
ax[2].set_ylabel('Height a.g.l (m)')
ax[0].xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter('%m-%d\n%H:%M'))
for ax_ in ax:
    ax_.grid()
fig.savefig(r'C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer\Review_resources\cloud_case_20221002.png',
            dpi=600, bbox_inches='tight')
# %%
test = pd.read_csv(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data/FMI.TBS.b1.20220928.0700.csv")

# %%
test['datetime (utc)'] = pd.to_datetime(test['datetime (utc)'])
test.replace(-9999.9, np.nan, inplace=True)
# test = test[np.abs(test['height_bme (m)']-290) < 10]
# %%
cda_case = cda[(cda['datetime'] > pd.Timestamp('2022-09-28 06:00')) & (cda['datetime'] < pd.Timestamp('2022-09-28 16:00'))]
with open('mcda_midbin_all.txt', 'r') as file: 
    mcda_midbin_all = json.loads(file.read())
size = 'water_0.6-40'
cda_midbin = np.array(mcda_midbin_all[size], dtype=float)
cda_midbin = cda_midbin[81:]
fig, ax = plt.subplots(3, 1, figsize=(9, 6), constrained_layout=True, sharex=True)
grp_avg = test.set_index('datetime (utc)').resample('5min').mean().reset_index()
p = ax[0].pcolormesh(grp_avg['datetime (utc)'],
                            cda_midbin,
                            grp_avg[[x for x in test.columns if '_mcda (dN/dlogDp)' in x]].T,
                            norm=LogNorm(vmax=10, vmin=0.01),
                            cmap='jet')
ax[0].set_yscale('log')
ax[0].set_ylabel(r'Size ($\mu m$)')
cbar = fig.colorbar(p, ax=ax[0])
cbar.ax.set_ylabel(r'dN/dlogDp ($cm^{-3}$)', rotation=90)
ax[1].plot(test['datetime (utc)'], test['ED_mcda (um)'], '.')
ax[1].plot(cda_case['datetime'], cda_case['effective diameter (µm)'], '.')
ax[2].plot(test['datetime (utc)'], test['height_bme (m)'], '.')
for ax_ in ax:
    ax_.grid()
# %%
