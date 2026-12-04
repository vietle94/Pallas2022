import pandas as pd
import numpy as np
import glob
import matplotlib.pyplot as plt

# %%
balloon = pd.concat([pd.read_csv(file) for file in
                           glob.glob(r"C:\Users\le\OneDrive - Ilmatieteen laitos\Campaigns\Pace2022\FMI balloon payload\Processed_data\*.csv")],
                           ignore_index=True)
balloon["datetime (utc)"] = pd.to_datetime(balloon["datetime (utc)"])
balloon.rename(columns={"datetime (utc)": "datetime"}, inplace=True)
balloon.replace(-9999.9, np.nan, inplace=True)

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
# case_time = np.array([
#     [pd.Timestamp('2022-10-02 10:00'), pd.Timestamp('2022-10-02 10:40')],
#     [pd.Timestamp('2022-10-02 14:00'), pd.Timestamp('2022-10-02 15:00')],
#     [pd.Timestamp('2022-10-04 06:00'), pd.Timestamp('2022-10-04 07:00')],
#     [pd.Timestamp('2022-10-04 14:40'), pd.Timestamp('2022-10-04 15:45')],
# ])

case_time = np.array([
    [pd.Timestamp('2022-10-02 10:00'), pd.Timestamp('2022-10-02 15:00')],
    [pd.Timestamp('2022-10-04 06:00'), pd.Timestamp('2022-10-04 15:45')],
])
# %%
fig, ax = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
for i in range(len(case_time)):
    case_balloon = balloon[balloon['datetime'].between(*case_time[i,:])]
    case_cda = cda[cda['datetime'].between(*case_time[i,:])]
    title = f"{case_time[i,0]:%Y-%m-%d \n%H:%M} – {case_time[i,1]:%H:%M}"
    ax[i].plot(case_balloon['ED_mcda (um)'], case_balloon['height_bme (m)'], '.', label='Balloon mCDA')
    ax[i].errorbar(case_cda['effective diameter (µm)'].mean(), 295,
                   xerr=case_cda['effective diameter (µm)'].std(), fmt='.', label='Station CDA')
    ax[i].grid()
    ax[i].set_xlabel('ED (µm)')
    ax[i].set_xlim(0, 20)
    ax[i].set_title(title)

ax[0].set_ylabel('Height a.g.l (m)')
handles, labels = ax[0].get_legend_handles_labels()
fig.subplots_adjust(bottom=0.2)
fig.legend(handles, labels, loc='lower center', ncol=2)
# fig.savefig(r'C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Review_answer\Review_resources/cloud_cases.png',
#             dpi=600, bbox_inches='tight')
# %%
