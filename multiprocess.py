import time
import random
import math
import multiprocessing as mp
import matplotlib.pyplot as plt
import platform
import cpuinfo

def generate_dataset(num_districts, values_per_district):
    dataset = []
    for i in range(num_districts):
        consumption = [random.uniform(100, 500) for _ in range(values_per_district)]
        production = [random.uniform(50, 400) for _ in range(values_per_district)]
        dataset.append((consumption, production))
    return dataset

def calculate_efficiency(data):
    consumption, production = data

    efficiency_sum = 0
    for c, p in zip(consumption, production):
        for _ in range(10):  # штучна нагрузка, збільши число тут для наглядності
            efficiency_sum += math.sqrt(p / (c + 1e-6)) * math.log(c + 1)

    return efficiency_sum / len(consumption)

# сіквенц

def run_sequential(dataset):
    results = []
    for district in dataset:
        results.append(calculate_efficiency(district))
    return results


# паралельно

def run_parallel(dataset, num_processes):
    with mp.Pool(processes=num_processes) as pool:
        results = pool.map(calculate_efficiency, dataset)
    return results

def benchmark(dataset, max_cores):
    sequential_time = None
    parallel_times = []
    speedups = []

    start = time.time()
    run_sequential(dataset)
    sequential_time = time.time() - start

    print(f"Час послідовно: {sequential_time:.2f} sec")

    for cores in range(1, max_cores + 1):
        start = time.time()
        run_parallel(dataset, cores)
        parallel_time = time.time() - start

        speedup = sequential_time / parallel_time
        parallel_times.append(parallel_time)
        speedups.append(speedup)

        print(f"К-ть ядер: {cores}, Час: {parallel_time:.2f}, Прискорення: {speedup:.2f}x")

    return sequential_time, parallel_times, speedups


#формула закону амдала

def amdahl_speedup(p, n):
    return 1 / ((1 - p) + (p / n))


# візуалізація

def plot_results(speedups, max_cores, p=0.9):
    cores = list(range(1, max_cores + 1))
    amdahl_values = [amdahl_speedup(p, n) for n in cores]

    plt.figure(figsize=(10, 6))
    plt.plot(cores, speedups, marker='o', label='Виміряне прискорення')
    plt.plot(cores, amdahl_values, linestyle='--', label=f'Передбачення за законом Амдала (P={p})')

    plt.xlabel("Число ядер процесора")
    plt.ylabel("Прискорення")
    plt.title("Реально паралельне прискорення vs передбачення Амдала")
    plt.legend()
    plt.grid(True)
    plt.show()

if __name__ == "__main__":
    NUM_DISTRICTS = 64
    VALUES_PER_DISTRICT = 200_000
    MAX_CORES = mp.cpu_count()
    CPU_NAME = cpuinfo.get_cpu_info()["brand_raw"]
    MACHINE_NAME = platform.machine()
    PLATFORM_NAME = platform.platform()

    print("Процесор:", CPU_NAME)
    print("Архітектура:", MACHINE_NAME)
    print("Платформа:", PLATFORM_NAME)
    print(f"Виявлено процесорних ядер: {MAX_CORES}")

    dataset = generate_dataset(NUM_DISTRICTS, VALUES_PER_DISTRICT)

    seq_time, par_times, speedups = benchmark(dataset, MAX_CORES)

    plot_results(speedups, MAX_CORES, p=0.9)