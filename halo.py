import xarray as xr
import matplotlib.pyplot as plt

# %%
df = xr.open_dataset(r"20220922_kenttarova_halo-doppler-lidar_a93d1483.nc")
df = df.sel(range=slice(None, 1000))
df = df.sel(time=slice('2022-09-22T09:00', '2022-09-22T10:00'))

df2 = xr.open_dataset(r"20220922_kenttarova_doppler-lidar-wind_a93d1483.nc")
df2 = df2.sel(height=slice(500, 1000))
df2 = df2.sel(time=slice('2022-09-22T09:00', '2022-09-22T10:00'))

horizontal_wind_speed = (df2['uwind']**2 + df2['vwind']**2)**0.5

# %%
df = xr.open_dataset(r"20220920_kenttarova_halo-doppler-lidar_a93d1483.nc")
df = df.sel(range=slice(None, 1000))
df = df.sel(time=slice('2022-09-20T07:00', '2022-09-20T08:00'))

df2 = xr.open_dataset(r"20220920_kenttarova_doppler-lidar-wind_a93d1483.nc")
df2 = df2.sel(height=slice(500, 1000))
df2 = df2.sel(time=slice('2022-09-20T07:00', '2022-09-20T08:00'))

horizontal_wind_speed = (df2['uwind']**2 + df2['vwind']**2)**0.5

# %%
fig, ax = plt.subplots(figsize=(3, 3), constrained_layout=True)
hws_mean = horizontal_wind_speed.mean(dim='time', skipna=True)
hws_std = horizontal_wind_speed.std(dim='time', skipna=True)

ax.errorbar(
	hws_mean,
	df2['height'],
	xerr=hws_std,
	fmt='o',
	ms=3,
	lw=1,
	capsize=2,
	color='k',
	ecolor='0.5',
)
ax.set_xlabel(r'Mean horizontal wind speed ($\mathrm{m\,s}^{-1}$)')
ax.set_ylabel('Height (m)')
ax.grid(True, alpha=0.3)
ax.set_xlim(0, 15)
ax.set_ylim(0, 1000)
save_date = df.time.dt.strftime('%Y%m%d').values[0]
fig.savefig(rf"C:\Users\le\OneDrive - Ilmatieteen laitos\PaCE_2022\ESSD special issue\Viet_et_al_2025\Ver2\Editor_reply/halo_wind_{save_date}.png", 
		dpi=300, bbox_inches='tight')

# %%