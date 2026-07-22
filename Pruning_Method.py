import numpy as np

# -------------------------------
# Load the MicroVSA test data
# -------------------------------
data = np.load("microvsa_test.npy")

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
# Keep the largest 50% of dimensions

keep_ratio = 0.50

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
