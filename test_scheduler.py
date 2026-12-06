
from scheduler import fcfs, sjn, round_robin

processes = [
    {"pid": "P1", "arrival": 0, "burst": 5},
    {"pid": "P2", "arrival": 1, "burst": 3},
    {"pid": "P3", "arrival": 2, "burst": 8},
    {"pid": "P4", "arrival": 3, "burst": 2}
]


def show_results(name, results, gantt):
    print("\n", name)
    print("-" * 40)

    for p in results:
        print(
            p["pid"],
            "Waiting:", p["waiting"],
            "Turnaround:", p["turnaround"]
        )

    avg_waiting = sum(
        p["waiting"] for p in results
    ) / len(results)

    avg_turnaround = sum(
        p["turnaround"] for p in results
    ) / len(results)

    print("Average Waiting:", avg_waiting)
    print("Average Turnaround:", avg_turnaround)
    print("Gantt Chart:", gantt)


results, gantt = fcfs(processes)
show_results("FCFS", results, gantt)

results, gantt = sjn(processes)
show_results("SJN", results, gantt)

results, gantt = round_robin(processes, 2)
show_results("Round Robin", results, gantt)

