# CS19 Lab 2 - CPU Scheduling and Banker's Algorithm

This lab has two Python programs that simulate operating system concepts.

1. **cpu_scheduling.py** simulates First Come First Serve (FCFS), Shortest Job First (SJF) and Round Robin (RR). FCFS and SJF are non-preemptive and RR is preemptive. For each algorithm it shows the Gantt chart, the timing of every process, and the average waiting and turnaround times.
2. **bankers_algorithm.py** implements the Banker's Algorithm. It tells you whether the system is in a safe or unsafe state and gives a safe sequence when there is one.

Both programs take their input from the console. You only need Python 3.8 or higher, and nothing has to be installed.

## Files

```
.
├── cpu_scheduling.py              CPU scheduling simulator
├── bankers_algorithm.py           Banker's Algorithm
├── samples/
│   ├── cpu_scheduling_input.txt   sample input for the scheduler
│   ├── cpu_scheduling_output.txt  output for that input
│   ├── bankers_input.txt          sample input for Banker's Algorithm
│   └── bankers_output.txt         output for that input
└── docs/
    └── showcase/                  high-resolution screenshots of the output
```

## How to run

### CPU scheduling

```bash
python3 cpu_scheduling.py
```

The program asks for:

- the number of processes
- the arrival time and burst time of each process (they are named P1, P2, and so on)
- the time quantum for Round Robin

To try it with the sample input instead of typing everything:

```bash
python3 cpu_scheduling.py < samples/cpu_scheduling_input.txt
```

### Banker's Algorithm

```bash
python3 bankers_algorithm.py
```

The program asks for the following, in order:

1. the number of processes and the number of resource types
2. the Allocation matrix, one row per process
3. the Maximum matrix
4. the Available resources

With the sample input:

```bash
python3 bankers_algorithm.py < samples/bankers_input.txt
```

## How the CPU scheduling part works

- **Turnaround time** is the completion time minus the arrival time.
- **Waiting time** is the turnaround time minus the burst time.
- **FCFS** runs the processes in the order they arrive.
- **SJF (non-preemptive)** picks the arrived process with the shortest burst whenever the CPU is free, and lets it finish. If two have the same burst, the one that arrived first goes first.
- **Round Robin** gives each process at most one time quantum. A process that has not finished goes to the back of the queue, and any process that arrives during that time slice is placed in the queue ahead of it.
- If the CPU has nothing to run, the Gantt chart shows an `IDLE` block.

## How the Banker's Algorithm part works

- Need is computed as Maximum minus Allocation for every process and resource.
- The program keeps a "work" copy of the available resources. It looks for an unfinished process whose Need fits in the work vector, pretends that process finishes, and adds its Allocation back to the work vector. This repeats until every process has finished (safe state) or no process can continue (unsafe state).
- The processes are checked in a circle, starting after the one that was just chosen. Any order in which everyone can finish counts as a safe sequence.

## Sample output

Banker's Algorithm (5 processes, 3 resource types):

```
Need Matrix:
P0: [7, 4, 3]
P1: [1, 2, 2]
P2: [6, 0, 0]
P3: [0, 1, 1]
P4: [4, 3, 1]

System is in a Safe State.
Safe Sequence: P1 -> P3 -> P4 -> P0 -> P2
```

CPU scheduling with the sample input (time quantum = 3):

```
First Come First Serve (FCFS) - Non-Preemptive
Gantt Chart (execution order):
|    P1    |  P2  |       P3       |     P4     |
0          5      8                16           22
Average Waiting Time    : 5.75
Average Turnaround Time : 11.25

Shortest Job First (SJF) - Non-Preemptive
Average Waiting Time    : 5.25
Average Turnaround Time : 10.75

Round Robin (time quantum = 3) - Preemptive
Average Waiting Time    : 8.50
Average Turnaround Time : 14.00
```

The complete output of both programs is in `samples/cpu_scheduling_output.txt` and `samples/bankers_output.txt`.

## Screenshots

The images below are in `docs/showcase/` at full resolution.

| Gantt charts (FCFS, SJF, Round Robin) | CPU scheduling output | Banker's Algorithm output |
|---|---|---|
| ![Gantt charts](docs/showcase/cpu_scheduling_gantt.png) | ![CPU scheduling output](docs/showcase/cpu_scheduling_output.png) | ![Banker's Algorithm output](docs/showcase/bankers_algorithm_output.png) |

## Notes

- The programs check the input. Counts must be at least 1, times cannot be negative, and a process cannot hold more of a resource than its Maximum.
- The safe sequence is printed with `->` so it displays properly in any console.
