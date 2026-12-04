"""
CPU Scheduling Simulator
========================
Simulates two non-preemptive algorithms and one preemptive algorithm:

    * First Come First Serve (FCFS)            - non-preemptive
    * Shortest Job First (SJF)                 - non-preemptive
    * Round Robin (RR), with a time quantum    - preemptive

For every algorithm the program prints:
    * a Gantt chart showing the execution order of the processes,
    * the completion, turnaround and waiting time of each process,
    * the average waiting time and the average turnaround time.

Input is read from the console (or piped in from a file).

Definitions used:
    turnaround time = completion time - arrival time
    waiting time    = turnaround time - burst time
"""

from collections import deque
from dataclasses import dataclass


@dataclass
class Process:
    """A process to schedule. Each simulation run works on fresh copies."""
    pid: str
    arrival: int
    burst: int
    completion: int = 0
    remaining: int = 0

    def __post_init__(self):
        # Work that still has to be done. It shrinks when Round Robin preempts a process.
        self.remaining = self.burst

    @property
    def turnaround(self):
        return self.completion - self.arrival

    @property
    def waiting(self):
        return self.turnaround - self.burst


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def add_segment(timeline, pid, start, end):
    """
    Append an execution slice (pid, start, end) to the timeline.
    If the same process keeps the CPU without a break, the slices are merged
    so the Gantt chart stays readable (e.g. a lone process in Round Robin).
    """
    if start == end:
        return
    if timeline and timeline[-1][0] == pid and timeline[-1][2] == start:
        timeline[-1] = (pid, timeline[-1][1], end)
    else:
        timeline.append((pid, start, end))


def render_gantt(timeline):
    """
    Build a text Gantt chart. Example:

        |   P1   |  P2  |  IDLE  |  P3  |
        0        5      8        11     15
    """
    if not timeline:
        return "(nothing to schedule)"

    # Width of each block: wide enough for the label and both time stamps,
    # and roughly proportional to the burst it represents.
    widths = [
        max(len(pid) + 2, len(str(start)) + 1, len(str(end)) + 1, (end - start) * 2)
        for pid, start, end in timeline
    ]

    bar = "|" + "".join(pid.center(w) + "|" for (pid, _, _), w in zip(timeline, widths))

    # Column where each block starts (the '|' separators), plus the final edge.
    edges = []
    col = 0
    for w in widths:
        edges.append(col)
        col += w + 1
    edges.append(col)

    # Put every time stamp right under the separator where that moment begins.
    stamps = [start for _, start, _ in timeline] + [timeline[-1][2]]
    ruler = [" "] * (col + max(len(str(t)) for t in stamps) + 1)
    for pos, t in zip(edges, stamps):
        for k, ch in enumerate(str(t)):
            ruler[pos + k] = ch

    return bar + "\n" + "".join(ruler).rstrip()


# ---------------------------------------------------------------------------
# Scheduling algorithms
# Each takes a list of Process objects, fills in their completion times and
# returns the timeline: a list of (pid, start, end) tuples.
# ---------------------------------------------------------------------------

def fcfs(processes):
    """First Come First Serve (non-preemptive): run in order of arrival."""
    # sorted() is stable, so processes that arrive together keep their input order.
    order = sorted(processes, key=lambda p: p.arrival)
    timeline = []
    time = 0

    for p in order:
        if time < p.arrival:                       # CPU is idle until this process arrives
            add_segment(timeline, "IDLE", time, p.arrival)
            time = p.arrival
        add_segment(timeline, p.pid, time, time + p.burst)
        time += p.burst
        p.completion = time

    return timeline


def sjf_non_preemptive(processes):
    """
    Shortest Job First (non-preemptive): when the CPU is free, pick the arrived
    process with the smallest burst time. A running process is never interrupted.
    Ties are broken by earlier arrival, then by input order.
    """
    not_arrived = sorted(processes, key=lambda p: p.arrival)
    ready = []
    timeline = []
    time = 0
    done = 0

    while done < len(processes):
        # Move every process that has arrived by now into the ready list.
        while not_arrived and not_arrived[0].arrival <= time:
            ready.append(not_arrived.pop(0))

        if not ready:                              # nothing has arrived yet: jump to the next arrival
            next_arrival = not_arrived[0].arrival
            add_segment(timeline, "IDLE", time, next_arrival)
            time = next_arrival
            continue

        job = min(ready, key=lambda p: (p.burst, p.arrival))
        ready.remove(job)

        add_segment(timeline, job.pid, time, time + job.burst)
        time += job.burst
        job.completion = time
        done += 1

    return timeline


def round_robin(processes, quantum):
    """
    Round Robin (preemptive): each process gets the CPU for at most `quantum`
    time units, then goes to the back of the ready queue.
    Processes that arrive during a slice join the queue before the process
    that was just preempted.
    """
    by_arrival = sorted(processes, key=lambda p: p.arrival)
    ready = deque()
    timeline = []
    time = 0
    next_idx = 0                                   # index of the next process not yet in the queue

    def admit(now):
        """Add every process that has arrived by time `now` to the ready queue."""
        nonlocal next_idx
        while next_idx < len(by_arrival) and by_arrival[next_idx].arrival <= now:
            ready.append(by_arrival[next_idx])
            next_idx += 1

    admit(time)
    while ready or next_idx < len(by_arrival):
        if not ready:                              # CPU is idle until the next arrival
            idle_until = by_arrival[next_idx].arrival
            add_segment(timeline, "IDLE", time, idle_until)
            time = idle_until
            admit(time)
            continue

        job = ready.popleft()
        run = min(quantum, job.remaining)          # run for one quantum, or until it finishes
        add_segment(timeline, job.pid, time, time + run)
        time += run
        job.remaining -= run

        admit(time)                                # new arrivals queue up first
        if job.remaining > 0:
            ready.append(job)                      # preempted: back of the queue
        else:
            job.completion = time

    return timeline


# ---------------------------------------------------------------------------
# Input and output
# ---------------------------------------------------------------------------

def read_int(prompt, minimum=0):
    """Keep asking until the user types a whole number >= minimum."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if value < minimum:
            print(f"  The value must be at least {minimum}.")
            continue
        return value


def show_results(title, timeline, processes):
    """Print the Gantt chart, the per-process table and the averages. Return the averages."""
    print()
    print("=" * 66)
    print(title)
    print("=" * 66)
    print("Gantt Chart (execution order):")
    print(render_gantt(timeline))
    print()
    print(f"{'Process':<10}{'Arrival':>9}{'Burst':>8}{'Completion':>12}{'Turnaround':>12}{'Waiting':>10}")
    print("-" * 66)
    for p in processes:
        print(f"{p.pid:<10}{p.arrival:>9}{p.burst:>8}{p.completion:>12}{p.turnaround:>12}{p.waiting:>10}")
    print("-" * 66)

    avg_wait = sum(p.waiting for p in processes) / len(processes)
    avg_turn = sum(p.turnaround for p in processes) / len(processes)
    print(f"Average Waiting Time    : {avg_wait:.2f}")
    print(f"Average Turnaround Time : {avg_turn:.2f}")
    return avg_wait, avg_turn


def main():
    print("=" * 66)
    print("CPU SCHEDULING SIMULATOR")
    print("=" * 66)

    n = read_int("Number of processes: ", 1)
    base = []
    for i in range(1, n + 1):
        arrival = read_int(f"Arrival time of P{i}: ", 0)
        burst = read_int(f"Burst time of P{i}: ", 1)
        base.append((f"P{i}", arrival, burst))
    quantum = read_int("Time quantum (for Round Robin): ", 1)

    algorithms = [
        ("First Come First Serve (FCFS) - Non-Preemptive", fcfs),
        ("Shortest Job First (SJF) - Non-Preemptive", sjf_non_preemptive),
        (f"Round Robin (time quantum = {quantum}) - Preemptive",
         lambda procs: round_robin(procs, quantum)),
    ]

    summary = []
    for title, algorithm in algorithms:
        # Fresh Process objects for every algorithm so the runs don't affect each other.
        processes = [Process(pid, arr, bur) for pid, arr, bur in base]
        timeline = algorithm(processes)
        avg_wait, avg_turn = show_results(title, timeline, processes)
        summary.append((title.split(" - ")[0], avg_wait, avg_turn))

    print()
    print("=" * 66)
    print("COMPARISON")
    print("=" * 66)
    print(f"{'Algorithm':<45}{'Avg Wait':>10}{'Avg Turn':>11}")
    print("-" * 66)
    for name, avg_wait, avg_turn in summary:
        print(f"{name:<45}{avg_wait:>10.2f}{avg_turn:>11.2f}")


if __name__ == "__main__":
    main()
