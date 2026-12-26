"""CPU scheduling algorithms used by the simulator.

Chart entries are (label, start_time, end_time). Labels are process IDs,
'IDLE', or 'CS' (context-switch overhead).
"""
from copy import deepcopy
from collections import deque


def prepare(processes):
    jobs = deepcopy(processes)
    return sorted(enumerate(jobs), key=lambda item: (item[1].arrival_time, item[0]))


def finish(process, time):
    process.completion_time = time
    process.turnaround_time = time - process.arrival_time
    process.waiting_time = process.turnaround_time - process.burst_time


def add_interval(chart, label, start, end):
    if end <= start:
        return
    if chart and chart[-1][0] == label and chart[-1][2] == start:
        chart[-1] = (label, chart[-1][1], end)
    else:
        chart.append((label, start, end))


def validate(processes, context_switch=0):
    if not isinstance(context_switch, int) or context_switch < 0:
        raise ValueError("Context switch time must be a non-negative integer.")
    seen = set()
    for p in processes:
        if not str(p.pid).strip() or str(p.pid) in seen:
            raise ValueError("Process IDs must be non-empty and unique.")
        seen.add(str(p.pid))
        if not isinstance(p.arrival_time, int) or p.arrival_time < 0:
            raise ValueError("Arrival time must be a non-negative integer.")
        if not isinstance(p.burst_time, int) or p.burst_time <= 0:
            raise ValueError("Burst time must be a positive integer.")
        if not isinstance(p.priority, int):
            raise ValueError("Priority must be an integer.")


def fcfs(processes, context_switch=0):
    return non_preemptive(processes, "fcfs", context_switch)


def sjf_non_preemptive(processes, context_switch=0):
    return non_preemptive(processes, "sjf", context_switch)


def priority_non_preemptive(processes, context_switch=0):
    return non_preemptive(processes, "priority", context_switch)


def non_preemptive(processes, mode, context_switch=0):
    validate(processes, context_switch)
    indexed = prepare(processes)
    jobs = [p for _, p in indexed]
    chart, time, completed, last_pid = [], 0, set(), None
    while len(completed) < len(jobs):
        ready = [(i, p) for i, p in indexed if i not in completed and p.arrival_time <= time]
        if not ready:
            next_time = min(p.arrival_time for i, p in indexed if i not in completed)
            add_interval(chart, "IDLE", time, next_time)
            time = next_time
            last_pid = None
            continue
        if mode == "fcfs":
            _, chosen = min(ready, key=lambda item: (item[1].arrival_time, item[0]))
        elif mode == "sjf":
            _, chosen = min(ready, key=lambda item: (item[1].burst_time, item[1].arrival_time, item[0]))
        else:
            _, chosen = min(ready, key=lambda item: (item[1].priority, item[1].arrival_time, item[0]))
        if last_pid is not None and last_pid != chosen.pid and context_switch:
            add_interval(chart, "CS", time, time + context_switch)
            time += context_switch
            # Non-preemptive dispatch decision remains committed once selected.
        if chosen.response_time == -1:
            chosen.response_time = time - chosen.arrival_time
        start = time
        time += chosen.remaining_time
        add_interval(chart, chosen.pid, start, time)
        chosen.remaining_time = 0
        finish(chosen, time)
        completed.add(next(i for i, p in indexed if p is chosen))
        last_pid = chosen.pid
    return jobs, chart


def srtf(processes, context_switch=0):
    return preemptive(processes, "srtf", context_switch)


def priority_preemptive(processes, context_switch=0):
    return preemptive(processes, "priority", context_switch)


def preemptive(processes, mode, context_switch=0):
    validate(processes, context_switch)
    indexed = prepare(processes)
    jobs = [p for _, p in indexed]
    chart, time, completed, last_pid = [], 0, 0, None
    switch_paid = False
    while completed < len(jobs):
        ready = [p for p in jobs if p.arrival_time <= time and p.remaining_time > 0]
        if not ready:
            next_time = min(p.arrival_time for p in jobs if p.remaining_time > 0)
            add_interval(chart, "IDLE", time, next_time)
            time = next_time
            last_pid = None
            switch_paid = False
            continue
        if mode == "srtf":
            p = min(ready, key=lambda x: (x.remaining_time, x.arrival_time, next(i for i, q in indexed if q is x)))
        else:
            p = min(ready, key=lambda x: (x.priority, x.arrival_time, next(i for i, q in indexed if q is x)))
        if last_pid is not None and p.pid != last_pid and context_switch and not switch_paid:
            add_interval(chart, "CS", time, time + context_switch)
            time += context_switch
            switch_paid = True
            continue  # Re-evaluate ready processes after the overhead.
        switch_paid = False
        if p.response_time == -1:
            p.response_time = time - p.arrival_time
        add_interval(chart, p.pid, time, time + 1)
        p.remaining_time -= 1
        time += 1
        last_pid = p.pid
        if p.remaining_time == 0:
            finish(p, time)
            completed += 1
    return jobs, chart


def round_robin(processes, quantum, context_switch=0):
    validate(processes, context_switch)
    if not isinstance(quantum, int) or quantum <= 0:
        raise ValueError("Time quantum must be a positive integer.")
    indexed = prepare(processes)
    jobs = [p for _, p in indexed]
    queue, chart = deque(), []
    time, index, completed, last_pid = 0, 0, 0, None
    while completed < len(jobs):
        while index < len(indexed) and indexed[index][1].arrival_time <= time:
            queue.append(indexed[index][1])
            index += 1
        if not queue:
            next_time = indexed[index][1].arrival_time
            add_interval(chart, "IDLE", time, next_time)
            time = next_time
            last_pid = None
            continue
        p = queue.popleft()
        if last_pid is not None and last_pid != p.pid and context_switch:
            add_interval(chart, "CS", time, time + context_switch)
            time += context_switch
            while index < len(indexed) and indexed[index][1].arrival_time <= time:
                queue.append(indexed[index][1])
                index += 1
        if p.response_time == -1:
            p.response_time = time - p.arrival_time
        run_time = min(quantum, p.remaining_time)
        add_interval(chart, p.pid, time, time + run_time)
        time += run_time
        p.remaining_time -= run_time
        while index < len(indexed) and indexed[index][1].arrival_time <= time:
            queue.append(indexed[index][1])
            index += 1
        if p.remaining_time > 0:
            queue.append(p)
        else:
            finish(p, time)
            completed += 1
        last_pid = p.pid
    return jobs, chart
