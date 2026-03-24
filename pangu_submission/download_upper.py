import cdsapi

c = cdsapi.Client()

c.retrieve('reanalysis-era5-pressure-levels', {
    'product_type': 'reanalysis',
    'variable': [
        'geopotential',
        'specific_humidity',
        'temperature',
        'u_component_of_wind',
        'v_component_of_wind',
    ],
    'pressure_level': [
        '1000','925','850','700','600',
        '500','400','300','250','200',
        '150','100','50'
    ],
    'year': '2023',
    'month': '01',
    'day': '01',
    'time': '00:00',
    'format': 'netcdf',
}, 'input_data/upper.nc')

print("Done! upper.nc downloaded.")
