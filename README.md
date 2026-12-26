# CPU Scheduling Simulator

A Python desktop application with a graphical interface that simulates, visualizes, and compares six CPU scheduling algorithms.

Built for the Operating Systems course (CET212) at Elsewedy University of Technology (SUTech), Fall 2026.

## Features

- Six scheduling algorithms: FCFS, SJF, SRTF, Priority, Priority Preemptive, and Round Robin
- Process management: add, edit, and delete processes (arrival time, burst time, priority)
- Gantt chart showing CPU execution, idle periods, and context-switch overhead
- Per-process metrics: completion, turnaround, waiting, and response time, plus averages
- Side-by-side comparison of all algorithms
- Configurable context-switch overhead and Round Robin time quantum
- CSV and PDF export of results

## Algorithms

| Algorithm | Selection rule | Type |
|---|---|---|
| FCFS | Earliest arrival first | Non-preemptive |
| SJF | Shortest CPU burst among ready processes | Non-preemptive |
| SRTF | Shortest remaining CPU time | Preemptive |
| Priority | Highest priority (smallest number) | Non-preemptive |
| Priority Preemptive | Preempts when a higher-priority process is ready | Preemptive |
| Round Robin | Ready-queue rotation with a time quantum | Time-sliced |

## Tech

- Python 3
- Tkinter (GUI, included with Python)

## How to run

```bash
cd CPU_Scheduling_Simulator_Classic
python main.py
```

## Testing

The scheduling logic was validated with 21 unit tests (`unittest`) and 600 simulations (100 deterministic process sets x 6 algorithms), covering metrics, idle intervals, context switching, Round Robin arrivals, tie-breaking, and input validation.

```bash
python -m unittest
```

## Limitations

- Single CPU, one CPU burst per process
- Integer time units; no I/O blocking or multi-core scheduling
- No priority aging, so starvation of low-priority processes is possible

## Possible future work

Multilevel Feedback Queue, I/O bursts, process states, and multi-core simulation.

## Screenshots

(add screenshots here)
