import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import cartopy.crs as ccrs
import cartopy.feature as cfeature

PROJECT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(PROJECT, 'output_data')

# Output files: Aug 25 uses no date suffix, others use _DD suffix
DAYS_INFO = [
    ('23', 'Aug 23'),
    ('24', 'Aug 24'),
    ('25', 'Aug 25'),   # already done, special filename
    ('26', 'Aug 26'),
    ('27', 'Aug 27'),
    ('28', 'Aug 28'),
]

# ERA5 global grid: 721 lat x 1440 lon
# lat: 90 → -90 in steps of 0.25°
# lon: 0 → 359.75 in steps of 0.25°
LAT = np.linspace(90, -90, 721)
LON = np.linspace(0, 359.75, 1440)

# Gulf of Mexico search region for storm center (Harvey track bounds)
# Lat 15–35°N, Lon 255–305°E (roughly -105 to -55°W)
LAT_MIN, LAT_MAX = 15.0, 35.0
LON_MIN, LON_MAX = 255.0, 305.0

lat_idx_top = int((90 - LAT_MAX) / 0.25)   # smaller index = higher lat
lat_idx_bot = int((90 - LAT_MIN) / 0.25)
lon_idx_left  = int(LON_MIN / 0.25)
lon_idx_right = int(LON_MAX / 0.25)

print(f"Search box: lat idx [{lat_idx_top}:{lat_idx_bot}], lon idx [{lon_idx_left}:{lon_idx_right}]")

track_lats = []
track_lons = []
track_labels = []
track_wind = []

for day, label in DAYS_INFO:
    if day == '25':
        surf_path = os.path.join(OUTPUT_DIR, 'harvey_output_surface.npy')
    else:
        surf_path = os.path.join(OUTPUT_DIR, f'harvey_output_surface_{day}.npy')

    if not os.path.exists(surf_path):
        print(f"WARNING: {surf_path} not found — skipping {label}.")
        continue

    surf = np.load(surf_path)
    # Output surface shape: (4, 721, 1440) — [msl, u10, v10, t2m]
    msl = surf[0]  # Pa
    u10 = surf[1]
    v10 = surf[2]

    # Restrict to Gulf of Mexico region
    msl_region = msl[lat_idx_top:lat_idx_bot, lon_idx_left:lon_idx_right]

    # Find minimum SLP index (storm center)
    flat_idx = np.argmin(msl_region)
    r, c = np.unravel_index(flat_idx, msl_region.shape)

    center_lat = LAT[lat_idx_top + r]
    center_lon = LON[lon_idx_left + c]
    min_msl_hpa = msl_region[r, c] / 100.0

    # Wind speed at storm center (global indices)
    gi_r = lat_idx_top + r
    gi_c = lon_idx_left + c
    wspd = np.sqrt(u10[gi_r, gi_c]**2 + v10[gi_r, gi_c]**2)

    track_lats.append(center_lat)
    track_lons.append(center_lon)
    track_labels.append(label)
    track_wind.append(wspd)

    print(f"{label}: lat={center_lat:.2f}°N, lon={center_lon:.2f}°E ({center_lon-360:.2f}°W), "
          f"min MSL={min_msl_hpa:.1f} hPa, wind={wspd:.1f} m/s")

if not track_lats:
    print("No track points found. Run the pipeline first.")
    exit(1)

# Convert lons for plotting (0-360 → keep as-is with PlateCarree transform handles it)
track_lons_plot = [lon if lon <= 180 else lon - 360 for lon in track_lons]

# --- Use Aug 25 output for wind speed background ---
surf25_path = os.path.join(OUTPUT_DIR, 'harvey_output_surface.npy')
surf25 = np.load(surf25_path)
u10_bg = surf25[1]
v10_bg = surf25[2]
wind_bg = np.sqrt(u10_bg**2 + v10_bg**2)

# Crop wind background to plot region
plot_lon_min, plot_lon_max = -100, -60
plot_lat_min, plot_lat_max = 15, 40

bg_lat_top = int((90 - plot_lat_max) / 0.25)
bg_lat_bot = int((90 - plot_lat_min) / 0.25)
bg_lon_left  = int((plot_lon_min + 360) / 0.25)
bg_lon_right = int((plot_lon_max + 360) / 0.25)

wind_crop = wind_bg[bg_lat_top:bg_lat_bot, bg_lon_left:bg_lon_right]
crop_lats  = LAT[bg_lat_top:bg_lat_bot]
crop_lons  = LON[bg_lon_left:bg_lon_right] - 360  # shift to -180..180

# --- Plot ---
fig = plt.figure(figsize=(12, 8))
ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
ax.set_extent([plot_lon_min, plot_lon_max, plot_lat_min, plot_lat_max], crs=ccrs.PlateCarree())

# Wind speed background
LLON, LLAT = np.meshgrid(crop_lons, crop_lats)
pcm = ax.pcolormesh(
    LLON, LLAT, wind_crop,
    transform=ccrs.PlateCarree(),
    cmap='YlOrRd',
    vmin=0, vmax=35,
    shading='auto',
    zorder=1
)
cbar = plt.colorbar(pcm, ax=ax, orientation='vertical', pad=0.02, shrink=0.85)
cbar.set_label('10-m Wind Speed (m/s)', fontsize=11)

# Map features
ax.add_feature(cfeature.LAND,       facecolor='lightgray', zorder=2)
ax.add_feature(cfeature.OCEAN,      facecolor='none',      zorder=2)
ax.add_feature(cfeature.COASTLINE,  linewidth=0.8,         zorder=3)
ax.add_feature(cfeature.BORDERS,    linewidth=0.5,         zorder=3)
ax.add_feature(cfeature.STATES,     linewidth=0.4,         zorder=3)
ax.add_feature(cfeature.LAKES,      facecolor='lightblue', alpha=0.5, zorder=3)
ax.gridlines(draw_labels=True, linewidth=0.4, color='gray', alpha=0.6, zorder=4)

# Track line
ax.plot(
    track_lons_plot, track_lats,
    '-o', color='royalblue', linewidth=2.5, markersize=10,
    transform=ccrs.PlateCarree(), zorder=5, label='Harvey track (00Z)'
)

# Label each point
for lat, lon, label, wspd in zip(track_lats, track_lons_plot, track_labels, track_wind):
    ax.annotate(
        f'{label}\n{wspd:.0f} m/s',
        xy=(lon, lat), xytext=(8, 8),
        textcoords='offset points',
        fontsize=9, fontweight='bold',
        color='navy',
        bbox=dict(boxstyle='round,pad=0.2', fc='white', alpha=0.7),
        transform=ccrs.PlateCarree(),
        zorder=6
    )

ax.legend(loc='upper left', fontsize=10)
ax.set_title('Hurricane Harvey — Pangu-Weather 24-h Forecast Track\n'
             'Storm Center = Min SLP in Gulf of Mexico region, 00Z Aug 23–28 2017',
             fontsize=12)

out_path = os.path.join(PROJECT, 'harvey_track.png')
plt.savefig(out_path, dpi=150, bbox_inches='tight')
print(f"\nSaved track map to: {out_path}")
plt.close()
