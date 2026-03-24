import cdsapi
import os

c = cdsapi.Client()

PROJECT = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(PROJECT, 'input_data')

# Days to download (Aug 25 already done)
DAYS = ['23', '24', '26', '27', '28']

PRESSURE_LEVELS = [
    '1000', '925', '850', '700', '600',
    '500', '400', '300', '250', '200', '150', '100', '50'
]

for day in DAYS:
    surf_path = os.path.join(INPUT_DIR, f'harvey_surface_{day}.nc')
    upper_path = os.path.join(INPUT_DIR, f'harvey_upper_{day}.nc')

    # --- Surface ---
    if os.path.exists(surf_path):
        print(f"[Aug {day}] Surface already exists, skipping download.")
    else:
        print(f"[Aug {day}] Downloading surface data...")
        c.retrieve('reanalysis-era5-single-levels', {
            'product_type': 'reanalysis',
            'variable': [
                'mean_sea_level_pressure',
                '10m_u_component_of_wind',
                '10m_v_component_of_wind',
                '2m_temperature',
            ],
            'year': '2017',
            'month': '08',
            'day': day,
            'time': '00:00',
            'format': 'netcdf',
        }, surf_path)
        print(f"[Aug {day}] Surface done: {surf_path}")

    # --- Upper air ---
    if os.path.exists(upper_path):
        print(f"[Aug {day}] Upper already exists, skipping download.")
    else:
        print(f"[Aug {day}] Downloading upper-air data...")
        c.retrieve('reanalysis-era5-pressure-levels', {
            'product_type': 'reanalysis',
            'variable': [
                'geopotential',
                'specific_humidity',
                'temperature',
                'u_component_of_wind',
                'v_component_of_wind',
            ],
            'pressure_level': PRESSURE_LEVELS,
            'year': '2017',
            'month': '08',
            'day': day,
            'time': '00:00',
            'format': 'netcdf',
        }, upper_path)
        print(f"[Aug {day}] Upper done: {upper_path}")

print("\nAll downloads complete.")
