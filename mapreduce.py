import os
import multiprocessing
from collections import defaultdict

def map_chunk(chunk_data):
    intermediate = []
    for line in chunk_data:
        if not line.strip():
            continue
        if " 404 " in line:
            intermediate.append(("HTTP_404", 1))
        elif " 500 " in line:
            intermediate.append(("HTTP_500", 1))
        try:
            if "[" in line and ":" in line:
                time_part = line.split("[")[1].split("]")[0]
                hour = time_part.split(":")[1]
                intermediate.append((f"Hour_{hour}", 1))
        except IndexError:
            continue
    return intermediate

def shuffle_and_sort(mapped_results):
    grouped_data = defaultdict(list)
    for result_list in mapped_results:
        for key, value in result_list:
            grouped_data[key].append(value)
    return grouped_data.items()

def reduce_key(item):
    key, values = item
    return key, sum(values)

def run_mapreduce(file_path):
    with open(file_path, "r") as f:
        lines = f.readlines()
    
    num_cores = multiprocessing.cpu_count()
    chunk_size = max(1, len(lines) // num_cores)
    chunks = [lines[i:i + chunk_size] for i in range(0, len(lines), chunk_size)]
    
    with multiprocessing.Pool(processes=num_cores) as pool:
        mapped_results = pool.map(map_chunk, chunks)
        
    shuffled_data = shuffle_and_sort(mapped_results)
    
    with multiprocessing.Pool(processes=num_cores) as pool:
        final_counts = pool.map(reduce_key, shuffled_data)
        
    return final_counts