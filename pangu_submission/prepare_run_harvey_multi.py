import os
import numpy as np
import netCDF4 as nc
import onnxruntime as ort

PROJECT = os.path.dirname(os.path.abspath(__file__))
INPUT_DIR = os.path.join(PROJECT, 'input_data')
OUTPUT_DIR = os.path.join(PROJECT, 'output_data')
MODEL_PATH = os.path.join(PROJECT, 'pangu_weather_24.onnx')

DAYS = ['23', '24', '26', '27', '28']

# --- Load ONNX model once ---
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
    surf_nc_path  = os.path.join(INPUT_DIR, f'harvey_surface_{day}.nc')
    upper_nc_path = os.path.join(INPUT_DIR, f'harvey_upper_{day}.nc')
    surf_npy_path  = os.path.join(INPUT_DIR, f'harvey_input_surface_{day}.npy')
    upper_npy_path = os.path.join(INPUT_DIR, f'harvey_input_upper_{day}.npy')
    out_surf_path  = os.path.join(OUTPUT_DIR, f'harvey_output_surface_{day}.npy')
    out_upper_path = os.path.join(OUTPUT_DIR, f'harvey_output_upper_{day}.npy')

    # --- Step 1: Convert .nc → .npy ---
    if os.path.exists(surf_npy_path) and os.path.exists(upper_npy_path):
        print(f"[Aug {day}] Input .npy already exists, skipping conversion.")
        input_surface = np.load(surf_npy_path)
        input_upper   = np.load(upper_npy_path)
    else:
        print(f"[Aug {day}] Converting .nc → .npy ...")

        surf_ds = nc.Dataset(surf_nc_path)
        msl = surf_ds['msl'][0].astype(np.float32)
        u10 = surf_ds['u10'][0].astype(np.float32)
        v10 = surf_ds['v10'][0].astype(np.float32)
        t2m = surf_ds['t2m'][0].astype(np.float32)
        surf_ds.close()

        input_surface = np.array([msl, u10, v10, t2m], dtype=np.float32)
        np.save(surf_npy_path, input_surface)
        print(f"  Surface shape: {input_surface.shape}")

        upper_ds = nc.Dataset(upper_nc_path)
        z = upper_ds['z'][0].astype(np.float32)
        q = upper_ds['q'][0].astype(np.float32)
        t = upper_ds['t'][0].astype(np.float32)
        u = upper_ds['u'][0].astype(np.float32)
        v = upper_ds['v'][0].astype(np.float32)
        upper_ds.close()

        input_upper = np.array([z, q, t, u, v], dtype=np.float32)
        np.save(upper_npy_path, input_upper)
        print(f"  Upper shape:   {input_upper.shape}")

    # --- Step 2: Run Pangu inference ---
    if os.path.exists(out_surf_path) and os.path.exists(out_upper_path):
        print(f"[Aug {day}] Output already exists, skipping inference.\n")
        continue

    print(f"[Aug {day}] Running Pangu-Weather inference (CPU) ...")
    output_upper, output_surface = session.run(
        None,
        {'input': input_upper, 'input_surface': input_surface}
    )

    np.save(out_surf_path, output_surface)
    np.save(out_upper_path, output_upper)
    print(f"  Output surface shape: {output_surface.shape}")
    print(f"  Output upper shape:   {output_upper.shape}")
    print(f"[Aug {day}] Done.\n")

print("All days processed.")
