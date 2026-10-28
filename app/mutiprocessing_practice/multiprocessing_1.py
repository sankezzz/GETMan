import multiprocessing
import time
import os

#this is a global variable to check IPC

shared_variable=0

def cpu_heavy(name,iterations):
    global shared_variable
    #os.getos.getpid() gets the os process id
    print(f"PID:{os.getpid()}, {name} starting")

    result=0
    for i in range(iterations):
        result+=(i*i)

    shared_variable+=1

    print(f"PID:{os.getpid()}, {name} is done and counter is at {shared_variable}")

if __name__=="__main__":
    print(f"[PID:{os.getpid()} - main master process is starting...")
    print(f"inital shared variable { shared_variable}")

    q=multiprocessing.Queue()

    p1=multiprocessing.Process(target=cpu_heavy,args=("Worker A", 30_000))
    p2=multiprocessing.Process(target=cpu_heavy,args=("Worker B", 30_000))

    start_time=time.time()

    p1.start()
    p2.start() #linux leverages fork to clone the current process

    #here we need to introduce ipc
    result1=q.get()
    result2=q.get()


    p1.join() #works exactly like waitos.getpid()() in c

    end_time=time.time()

    print(f"\n[PID: {os.getpid()}] All processes finished in {end_time - start_time:.2f} seconds.")

    print(f"[PID: {os.getpid()}] Main process shared_counter is STILL: {shared_variable}")

    print("Results after enabling queue")
    print(f"\n[PID: {os.getpid()}] Master Process received:")
    print(f"Result 1: {result1}")
    print(f"Result 2: {result2}")

"""
Here one issue still arises which is the ipc is not htehre as both the processes increase the counter ontheir own and have no communicatio
"""
