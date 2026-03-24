import cdsapi

c = cdsapi.Client()

# Download surface variables
c.retrieve('reanalysis-era5-single-levels', {
    'product_type': 'reanalysis',
    'variable': [
        'mean_sea_level_pressure',
        '10m_u_component_of_wind',
        '10m_v_component_of_wind',
        '2m_temperature',
    ],
    'year': '2023',
    'month': '01',
    'day': '01',
    'time': '00:00',
    'format': 'netcdf',
}, 'input_data/surface.nc')

print("Done! surface.nc downloaded.")
