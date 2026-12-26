class Process:
    def __init__(self, pid, arrival_time, burst_time, priority):
        self.pid = str(pid)
        self.arrival_time = int(arrival_time)
        self.burst_time = int(burst_time)
        self.priority = int(priority)
        self.remaining_time = self.burst_time
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1
