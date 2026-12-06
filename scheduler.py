from collections import deque


def calculate_results(processes, gantt):
    results = []

    for process in processes:
        pid = process["pid"]
        arrival = process["arrival"]
        burst = process["burst"]

        completion = max(
            end for name, start, end in gantt if name == pid
        )

        turnaround = completion - arrival
        waiting = turnaround - burst

        results.append({
            "pid": pid,
            "arrival": arrival,
            "burst": burst,
            "completion": completion,
            "turnaround": turnaround,
            "waiting": waiting
        })

    return results


def fcfs(processes):
    processes = sorted(processes, key=lambda p: p["arrival"])
    gantt = []
    time = 0

    for p in processes:
        if time < p["arrival"]:
            gantt.append(("Idle", time, p["arrival"]))
            time = p["arrival"]

        start = time
        time += p["burst"]
        gantt.append((p["pid"], start, time))

    return calculate_results(processes, gantt), gantt


def sjn(processes):
    remaining = processes.copy()
    gantt = []
    time = 0

    while remaining:
        available = [p for p in remaining if p["arrival"] <= time]

        if not available:
            next_arrival = min(p["arrival"] for p in remaining)
            gantt.append(("Idle", time, next_arrival))
            time = next_arrival
            continue

        selected = min(available, key=lambda p: (p["burst"], p["arrival"]))

        start = time
        time += selected["burst"]
        gantt.append((selected["pid"], start, time))
        remaining.remove(selected)

    return calculate_results(processes, gantt), gantt


def round_robin(processes, quantum):
    if quantum <= 0:
        raise ValueError("Quantum must be greater than zero")

    processes = sorted(processes, key=lambda p: p["arrival"])
    remaining = {p["pid"]: p["burst"] for p in processes}

    queue = deque()
    gantt = []
    time = 0
    index = 0

    while index < len(processes) or queue:
        if not queue:
            if time < processes[index]["arrival"]:
                next_arrival = processes[index]["arrival"]
                gantt.append(("Idle", time, next_arrival))
                time = next_arrival

        while index < len(processes) and processes[index]["arrival"] <= time:
            queue.append(processes[index])
            index += 1

        if not queue:
            continue

        current = queue.popleft()
        pid = current["pid"]

        start = time
        execution = min(quantum, remaining[pid])

        time += execution
        remaining[pid] -= execution

        gantt.append((pid, start, time))

        while index < len(processes) and processes[index]["arrival"] <= time:
            queue.append(processes[index])
            index += 1

        if remaining[pid] > 0:
            queue.append(current)

    return calculate_results(processes, gantt), gantt
