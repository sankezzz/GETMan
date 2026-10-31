import multiprocessing
import os

def cpu_heavy_task(name, iterations, result_queue):
    print(f"[PID: {os.getpid()}] {name} starting...")

    result = 0
    for i in range(iterations):
        result += (i * i)

    # Serialize the data and push it into the IPC pipe
    result_queue.put({name: result})

    print(f"[PID: {os.getpid()}] {name} pushed data to queue and is exiting.")

if __name__ == "__main__":
    print(f"[PID: {os.getpid()}] Master Process starting...")

    # 1. Create the IPC Queue
    # This allocates the OS pipe and the semaphores needed to prevent race conditions
    q = multiprocessing.Queue()

    # 2. Pass the queue reference into the workers
    p1 = multiprocessing.Process(target=cpu_heavy_task, args=("Worker-A", 10_000_000, q))
    p2 = multiprocessing.Process(target=cpu_heavy_task, args=("Worker-B", 10_000_000, q))

    p1.start()
    p2.start()

    # 3. Retrieve the results
    # q.get() is a blocking operation, exactly like reading from a pipe in C.
    # The master process pauses execution here until bytes are available to read.
    result1 = q.get()
    result2 = q.get()

    # 4. Clean up the processes
    p1.join()
    p2.join()

    print(f"\n[PID: {os.getpid()}] Master Process received:")
    print(f"Result 1: {result1}")
    print(f"Result 2: {result2}")
