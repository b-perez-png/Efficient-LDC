import numpy as np

# -------------------------------
# Load the MicroVSA test data
# -------------------------------
import numpy as np
import os

for f in os.listdir("test_data"):
    if f.endswith("_sample.npy"):
        try:
            data = np.load("test_data/" + f)
            print(f, data.shape)
        except Exception as e:
            print(f, "ERROR:", e)

data = np.load("test_data/har_64_sample.npy")

# data is assumed to have shape:
# (num_samples, hv_dimension)

print("Dataset shape:", data.shape)

# -------------------------------
# Compute magnitude of each HV dimension
# -------------------------------

# Average absolute value of each dimension
dimension_magnitude = np.mean(np.abs(data), axis=0)

# -------------------------------
# Choose a pruning threshold
# -------------------------------

# Example:


keep_ratio = 0.10

threshold = np.percentile(
    dimension_magnitude,
    (1 - keep_ratio) * 100
)

# -------------------------------
# Generate active dimension list
# -------------------------------

active_dims = np.where(
    dimension_magnitude >= threshold
)[0]

print("Keeping", len(active_dims), "dimensions")

# -------------------------------
# Prune the dataset
# -------------------------------

pruned_data = data[:, active_dims]

print("Pruned shape:", pruned_data.shape)

# -------------------------------
# Save results
# -------------------------------

np.save("active_dims.npy", active_dims)
np.save("microvsa_test_pruned.npy", pruned_data)

with open("active_dims.h", "w") as f:
    f.write(f"#define ACTIVE_DIM {len(active_dims)}\n")
    f.write("static const uint16_t active_aims[] = {")
    f.write(",".join(map(str, active_dims)))
    f.write("};\n")

