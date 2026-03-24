import cdsapi
import os

c = cdsapi.Client()

PROJECT = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(PROJECT, 'input_data')

YEAR = '2005'
MONTH = '08'
DAYS = ['24', '25', '26', '27', '28', '29']

PRESSURE_LEVELS = [
    '1000', '925', '850', '700', '600',
    '500', '400', '300', '250', '200', '150', '100', '50'
]

for day in DAYS:
    surf_path  = os.path.join(INPUT_DIR, f'katrina_surface_{day}.nc')
    upper_path = os.path.join(INPUT_DIR, f'katrina_upper_{day}.nc')

    if os.path.exists(surf_path):
        print(f"[Katrina Aug {day}] Surface already exists, skipping.")
    else:
        print(f"[Katrina Aug {day}] Downloading surface data...")
        c.retrieve('reanalysis-era5-single-levels', {
            'product_type': 'reanalysis',
            'variable': [
                'mean_sea_level_pressure',
                '10m_u_component_of_wind',
                '10m_v_component_of_wind',
                '2m_temperature',
            ],
            'year': YEAR,
            'month': MONTH,
            'day': day,
            'time': '00:00',
            'format': 'netcdf',
        }, surf_path)
        print(f"[Katrina Aug {day}] Surface done.")

    if os.path.exists(upper_path):
        print(f"[Katrina Aug {day}] Upper already exists, skipping.")
    else:
        print(f"[Katrina Aug {day}] Downloading upper-air data...")
        c.retrieve('reanalysis-era5-pressure-levels', {
            'product_type': 'reanalysis',
            'variable': [
                'geopotential', 'specific_humidity', 'temperature',
                'u_component_of_wind', 'v_component_of_wind',
            ],
            'pressure_level': PRESSURE_LEVELS,
            'year': YEAR,
            'month': MONTH,
            'day': day,
            'time': '00:00',
            'format': 'netcdf',
        }, upper_path)
        print(f"[Katrina Aug {day}] Upper done.")

print("\nKatrina downloads complete.")
