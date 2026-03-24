import cdsapi

c = cdsapi.Client()

# Harvey made landfall August 25, 2017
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
    'day': '25',
    'time': '00:00',
    'format': 'netcdf',
}, 'input_data/harvey_surface.nc')

print("Done! harvey_surface.nc downloaded.")
