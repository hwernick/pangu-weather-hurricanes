import numpy as np
import matplotlib.pyplot as plt

out = np.load('output_data/output_surface.npy')

# 2m temperature (index 3), convert Kelvin to Celsius
temp_c = out[3] - 273.15

plt.figure(figsize=(14, 6))
plt.imshow(temp_c, cmap='RdBu_r', origin='upper')
plt.colorbar(label='Temperature (°C)')
plt.title('Pangu-Weather 24hr Forecast: 2m Temperature (Jan 2, 2023 00:00 UTC)')
plt.xlabel('Longitude')
plt.ylabel('Latitude')
plt.tight_layout()
plt.savefig('forecast_temperature.png', dpi=150)
plt.show()
print("Saved forecast_temperature.png!")
