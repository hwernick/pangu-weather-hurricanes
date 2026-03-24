import numpy as np
import netCDF4 as nc

# Surface
surf = nc.Dataset('input_data/harvey_surface.nc')
msl = surf['msl'][0]
u10 = surf['u10'][0]
v10 = surf['v10'][0]
t2m = surf['t2m'][0]
input_surface = np.array([msl, u10, v10, t2m], dtype=np.float32)
np.save('input_data/harvey_input_surface.npy', input_surface)
print("Surface shape:", input_surface.shape)

# Upper
upper = nc.Dataset('input_data/harvey_upper.nc')
z = upper['z'][0]
q = upper['q'][0]
t = upper['t'][0]
u = upper['u'][0]
v = upper['v'][0]
input_upper = np.array([z, q, t, u, v], dtype=np.float32)
np.save('input_data/harvey_input_upper.npy', input_upper)
print("Upper shape:", input_upper
cat > inference_harvey.py << 'EOF'
import os
import numpy as np
import onnx
import onnxruntime as ort

options = ort.SessionOptions()
options.enable_cpu_mem_arena = False
options.enable_mem_pattern = False
options.enable_mem_reuse = False
options.intra_op_num_threads = 1

model_24 = onnx.load('pangu_weather_24.onnx')
ort_session = ort.InferenceSession('pangu_weather_24.onnx', sess_options=options, providers=['CPUExecutionProvider'])

input = np.load('input_data/harvey_input_upper.npy').astype(np.float32)
input_surface = np.load('input_data/harvey_input_surface.npy').astype(np.float32)

output, output_surface = ort_session.run(None, {'input': input, 'input_surface': input_surface})

np.save('output_data/harvey_output_upper.npy', output)
np.save('output_data/harvey_output_surface.npy', output_surface)
print("Harvey inference done!")
