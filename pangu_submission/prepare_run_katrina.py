import os
import numpy as np
import netCDF4 as nc
import onnxruntime as ort

PROJECT = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(PROJECT, 'input_data')
OUTPUT_DIR = os.path.join(PROJECT, 'output_data')
MODEL_PATH = os.path.join(PROJECT, 'pangu_weather_24.onnx')

STORM = 'katrina'
DAYS = ['24', '25', '26', '27', '28', '29']

print("Loading Pangu-Weather model...")
options = ort.SessionOptions()
options.enable_cpu_mem_arena = False
options.enable_mem_pattern = False
options.enable_mem_reuse = False
options.intra_op_num_threads = 1

session = ort.InferenceSession(
    MODEL_PATH, sess_options=options, providers=['CPUExecutionProvider']
)
print("Model loaded.\n")

for day in DAYS:
    surf_nc_path   = os.path.join(INPUT_DIR,  f'{STORM}_surface_{day}.nc')
    upper_nc_path  = os.path.join(INPUT_DIR,  f'{STORM}_upper_{day}.nc')
    surf_npy_path  = os.path.join(INPUT_DIR,  f'{STORM}_input_surface_{day}.npy')
    upper_npy_path = os.path.join(INPUT_DIR,  f'{STORM}_input_upper_{day}.npy')
    out_surf_path  = os.path.join(OUTPUT_DIR, f'{STORM}_output_surface_{day}.npy')
    out_upper_path = os.path.join(OUTPUT_DIR, f'{STORM}_output_upper_{day}.npy')

    if os.path.exists(surf_npy_path) and os.path.exists(upper_npy_path):
        print(f"[Katrina Aug {day}] .npy inputs exist, loading...")
        input_surface = np.load(surf_npy_path)
        input_upper   = np.load(upper_npy_path)
    else:
        print(f"[Katrina Aug {day}] Converting .nc → .npy ...")
        surf_ds = nc.Dataset(surf_nc_path)
        input_surface = np.array([
            surf_ds['msl'][0], surf_ds['u10'][0],
            surf_ds['v10'][0], surf_ds['t2m'][0]
        ], dtype=np.float32)
        surf_ds.close()
        np.save(surf_npy_path, input_surface)

        upper_ds = nc.Dataset(upper_nc_path)
        input_upper = np.array([
            upper_ds['z'][0], upper_ds['q'][0], upper_ds['t'][0],
            upper_ds['u'][0], upper_ds['v'][0]
        ], dtype=np.float32)
        upper_ds.close()
        np.save(upper_npy_path, input_upper)
        print(f"  Surface: {input_surface.shape}  Upper: {input_upper.shape}")

    if os.path.exists(out_surf_path) and os.path.exists(out_upper_path):
        print(f"[Katrina Aug {day}] Output exists, skipping inference.\n")
        continue

    print(f"[Katrina Aug {day}] Running inference...")
    output_upper, output_surface = session.run(
        None, {'input': input_upper, 'input_surface': input_surface}
    )
    np.save(out_surf_path, output_surface)
    np.save(out_upper_path, output_upper)
    print(f"[Katrina Aug {day}] Done. Surface: {output_surface.shape}\n")

print("Katrina inference complete.")
