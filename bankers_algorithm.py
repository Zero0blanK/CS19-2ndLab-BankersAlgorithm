"""
Banker's Algorithm
==================
Checks whether the system is in a SAFE state, i.e. whether there is an order
in which every process can finish without the system deadlocking.

Input (from the console):
    1. Number of processes
    2. Number of resource types
    3. Allocation matrix  (one row per process)
    4. Maximum matrix     (one row per process)
    5. Available vector   (one value per resource type)

Derived:
    Need[i][j] = Maximum[i][j] - Allocation[i][j]

Output:
    * the Need matrix
    * whether the system is in a safe state or an unsafe state
    * a safe sequence of processes (if one exists)
"""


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


def read_vector(label, length):
    """Read exactly `length` non-negative integers separated by spaces."""
    while True:
        parts = input(f"{label} ({length} values, space-separated): ").split()
        if len(parts) != length:
            print(f"  Please enter exactly {length} values.")
            continue
        try:
            values = [int(x) for x in parts]
        except ValueError:
            print("  All values must be whole numbers.")
            continue
        if any(v < 0 for v in values):
            print("  Values cannot be negative.")
            continue
        return values


def read_matrix(name, rows, cols):
    """Read a rows x cols matrix, one row per process."""
    print(f"Enter the {name} matrix:")
    return [read_vector(f"  {name} P{i}", cols) for i in range(rows)]


def compute_need(allocation, maximum):
    """Need = Maximum - Allocation, element by element."""
    return [
        [maximum[i][j] - allocation[i][j] for j in range(len(allocation[i]))]
        for i in range(len(allocation))
    ]


def safety_check(available, allocation, need):
    """
    Safety algorithm.

    Repeatedly look for a process whose remaining need fits in the work
    vector (what is currently free). If one is found, assume it runs to
    completion and gives back everything it holds. If every process can be
    finished this way, the state is safe.

    The scan goes round the processes, starting after the last one granted.
    Any order that finishes everybody is a valid safe sequence.

    Returns (is_safe, safe_sequence_of_process_indices).
    """
    n = len(allocation)
    m = len(available)
    work = list(available)
    finished = [False] * n
    sequence = []

    i = 0
    misses = 0                       # consecutive processes that could not be granted
    while len(sequence) < n:
        if misses >= n:             # a full round with no progress: no safe order exists
            return False, sequence

        if not finished[i] and all(need[i][j] <= work[j] for j in range(m)):
            for j in range(m):      # process i finishes and releases its allocation
                work[j] += allocation[i][j]
            finished[i] = True
            sequence.append(i)
            misses = 0
        else:
            misses += 1

        i = (i + 1) % n

    return True, sequence


def main():
    print("=" * 60)
    print("BANKER'S ALGORITHM - SAFETY CHECK")
    print("=" * 60)

    n = read_int("Number of processes: ", 1)
    m = read_int("Number of resource types: ", 1)

    allocation = read_matrix("Allocation", n, m)
    maximum = read_matrix("Maximum", n, m)
    available = read_vector("Available resources", m)

    # Each process cannot hold more than it said it would ever need.
    for i in range(n):
        for j in range(m):
            if allocation[i][j] > maximum[i][j]:
                print(f"\nInvalid input: Allocation of P{i} exceeds its Maximum for resource {j}.")
                return

    need = compute_need(allocation, maximum)

    print()
    print("Need Matrix:")
    for i in range(n):
        print(f"P{i}: {need[i]}")
    print()

    is_safe, sequence = safety_check(available, allocation, need)

    if is_safe:
        print("System is in a Safe State.")
        print("Safe Sequence: " + " -> ".join(f"P{i}" for i in sequence))
    else:
        print("System is in an Unsafe State.")
        print("Safe Sequence: none (the system may deadlock)")


if __name__ == "__main__":
    main()
