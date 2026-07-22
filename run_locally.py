import numpy as np
import time
import subprocess
import os

# compile your C code (Vanilla LDC only)
os.system("gcc -O3 -DMICROVSA_IMPL=MICROVSA_IMPL_VANILLA_LDC *.c -o microvsa_local")

# load HAR test data
data = np.loadtxt("test_data/har_d64/test_x.txt")
labels = np.loadtxt("test_data/har_d64/test_y.txt")

latencies = []

for i in range(50):  # test subset
    start = time.time()

    # pass one sample via stdin (modify if needed)
    np.savetxt("input.txt", data[i], fmt="%d")

    os.system("./microvsa_local < input.txt > out.txt")

    end = time.time()
    latencies.append((end - start) * 1000)

print("Avg latency (ms):", np.mean(latencies))
