import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.lines as mlines
import cartopy.crs as ccrs
import cartopy.feature as cfeature

PROJECT = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(PROJECT, 'output_data')

# ERA5 global grid
LAT = np.linspace(90, -90, 721)
LON = np.linspace(0, 359.75, 1440)

# Gulf of Mexico + SE US search region
LAT_MIN, LAT_MAX = 15.0, 38.0
LON_MIN, LON_MAX = 255.0, 310.0

lat_idx_top  = int((90 - LAT_MAX) / 0.25)
lat_idx_bot  = int((90 - LAT_MIN) / 0.25)
lon_idx_left = int(LON_MIN / 0.25)
lon_idx_right= int(LON_MAX / 0.25)


def get_track(storm, days, year, special_day=None, special_suffix=None,
              day_boxes=None):
    """Extract min-SLP storm center from each day's output surface array.

    day_boxes: optional dict mapping day string → (lat_min, lat_max, lon_min, lon_max)
               to override the default search box for specific days.
    """
    lats, lons, labels, msls = [], [], [], []
    for day in days:
        if special_day and day == special_day:
            path = os.path.join(OUTPUT_DIR, special_suffix)
        else:
            path = os.path.join(OUTPUT_DIR, f'{storm}_output_surface_{day}.npy')

        if not os.path.exists(path):
            print(f"  WARNING: {path} not found — skipping.")
            continue

        surf = np.load(path)
        msl = surf[0]  # Pa

        # Per-day bounding box override, or fall back to global default
        if day_boxes and day in day_boxes:
            lmin, lmax, omin, omax = day_boxes[day]
            r_top  = int((90 - lmax) / 0.25)
            r_bot  = int((90 - lmin) / 0.25)
            c_left = int(omin / 0.25)
            c_right= int(omax / 0.25)
        else:
            r_top, r_bot, c_left, c_right = lat_idx_top, lat_idx_bot, lon_idx_left, lon_idx_right

        region = msl[r_top:r_bot, c_left:c_right]
        r, c = np.unravel_index(np.argmin(region), region.shape)

        clat = LAT[r_top + r]
        clon = LON[c_left + c]
        min_hpa = region[r, c] / 100.0

        lats.append(clat)
        lons.append(clon if clon <= 180 else clon - 360)
        labels.append(f'Aug {day}')
        msls.append(min_hpa)

        print(f"  [{storm.capitalize()} Aug {day} {year}] "
              f"lat={clat:.2f}N  lon={clon-360:.2f}W  MSL={min_hpa:.1f} hPa")

    return lats, lons, labels, msls


print("=== Harvey (2017) ===")
harvey_days = ['23', '24', '25', '26', '27', '28']
hlats, hlons, hlabels, hmsls = get_track(
    'harvey', harvey_days, 2017,
    special_day='25', special_suffix='harvey_output_surface.npy'
)

print("\n=== Katrina (2005) ===")
katrina_days = ['24', '25', '26', '27', '28', '29']
klats, klons, klabels, kmsls = get_track('katrina', katrina_days, 2005)

print("\n=== Ida (2021) ===")
ida_days = ['26', '27', '28', '29', '30', '31']
# Aug 26-27: Ida was in the Caribbean (~15-25°N, 270-295°E / -90 to -65°W)
# Restrict early days to avoid the deeper Pacific low at ~102-105°W
ida_day_boxes = {
    '26': (10.0, 28.0, 270.0, 295.0),  # Caribbean: -90 to -65°W
    '27': (10.0, 28.0, 270.0, 295.0),  # Caribbean: -90 to -65°W
}
ilats, ilons, ilabels, imsls = get_track('ida', ida_days, 2021, day_boxes=ida_day_boxes)

# --- Plot ---
fig = plt.figure(figsize=(14, 9))
ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
ax.set_extent([-105, -60, 14, 42], crs=ccrs.PlateCarree())

# Background features
ax.add_feature(cfeature.OCEAN,     facecolor='#d0e8f5', zorder=1)
ax.add_feature(cfeature.LAND,      facecolor='#e8e4d8', zorder=2)
ax.add_feature(cfeature.COASTLINE, linewidth=0.9,       zorder=3)
ax.add_feature(cfeature.BORDERS,   linewidth=0.6,       zorder=3)
ax.add_feature(cfeature.STATES,    linewidth=0.4, edgecolor='gray', zorder=3)
ax.add_feature(cfeature.LAKES,     facecolor='#d0e8f5', alpha=0.8, zorder=3)
gl = ax.gridlines(draw_labels=True, linewidth=0.4, color='gray',
                  alpha=0.5, linestyle='--', zorder=4)
gl.top_labels = False
gl.right_labels = False

STORM_STYLES = {
    'Harvey':  {'color': 'royalblue',   'marker': 'o'},
    'Katrina': {'color': 'crimson',     'marker': 's'},
    'Ida':     {'color': 'darkorange',  'marker': '^'},
}

def plot_track(ax, lats, lons, labels, msls, name, style, year):
    color  = style['color']
    marker = style['marker']

    # Scale marker size by intensity (lower MSL = bigger marker)
    sizes = [max(6, 18 - (msl - 920) * 0.08) for msl in msls]

    ax.plot(lons, lats, '-', color=color, linewidth=2.5,
            transform=ccrs.PlateCarree(), zorder=5)

    for lat, lon, label, msl, sz in zip(lats, lons, labels, msls, sizes):
        ax.plot(lon, lat, marker=marker, color=color, markersize=sz,
                markeredgecolor='white', markeredgewidth=0.8,
                transform=ccrs.PlateCarree(), zorder=6)

        # Annotation: date + MSL
        offset = (6, 6)
        # Nudge to avoid overlap at crowded spots
        if name == 'Katrina' and label in ('Aug 29',):
            offset = (6, -14)
        if name == 'Ida' and label in ('Aug 29',):
            offset = (-52, 6)

        ax.annotate(
            f'{label}\n{msl:.0f} hPa',
            xy=(lon, lat), xytext=offset,
            textcoords='offset points',
            fontsize=7.5, color=color, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.15', fc='white', alpha=0.65, ec='none'),
            transform=ccrs.PlateCarree(), zorder=7
        )

plot_track(ax, hlats, hlons, hlabels, hmsls, 'Harvey',  STORM_STYLES['Harvey'],  2017)
plot_track(ax, klats, klons, klabels, kmsls, 'Katrina', STORM_STYLES['Katrina'], 2005)
plot_track(ax, ilats, ilons, ilabels, imsls, 'Ida',     STORM_STYLES['Ida'],     2021)

# Legend
legend_handles = [
    mlines.Line2D([], [], color=STORM_STYLES['Harvey']['color'],
                  marker='o', markersize=8, linewidth=2,
                  label='Hurricane Harvey (Aug 23–28, 2017)'),
    mlines.Line2D([], [], color=STORM_STYLES['Katrina']['color'],
                  marker='s', markersize=8, linewidth=2,
                  label='Hurricane Katrina (Aug 24–29, 2005)'),
    mlines.Line2D([], [], color=STORM_STYLES['Ida']['color'],
                  marker='^', markersize=8, linewidth=2,
                  label='Hurricane Ida (Aug 26–31, 2021)'),
]
ax.legend(handles=legend_handles, loc='upper right', fontsize=10,
          framealpha=0.9, edgecolor='gray')

ax.set_title(
    'Gulf Coast Hurricanes — Pangu-Weather 24-h Forecast Tracks (00Z)\n'
    'Storm center = Min SLP in Gulf of Mexico / SE US region',
    fontsize=12
)

out_path = os.path.join(PROJECT, 'three_hurricanes_track.png')
plt.savefig(out_path, dpi=150, bbox_inches='tight')
print(f"\nSaved to: {out_path}")
plt.close()
