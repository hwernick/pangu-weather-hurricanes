import numpy as np
import netCDF4 as nc

# Surface variables
surf = nc.Dataset('input_data/surface.nc')
msl = surf['msl'][0]
u10 = surf['u10'][0]
v10 = surf['v10'][0]
t2m = surf['t2m'][0]
input_surface = np.array([msl, u10, v10, t2m], dtype=np.float32)
np.save('input_data/input_surface.npy', input_surface)
print("Surface shape:", input_surface.shape)

# Upper air variables
upper = nc.Dataset('input_data/upper.nc')
z = upper['z'][0]
q = upper['q'][0]
t = upper['t'][0]
u = upper['u'][0]
v = upper['v'][0]
input_upper = np.array([z, q, t, u, v], dtype=np.float32)
np.save('input_data/input_upper.npy', input_upper)
print("Upper shape:", input_upper.shape)

print("Done! Input files ready.")
