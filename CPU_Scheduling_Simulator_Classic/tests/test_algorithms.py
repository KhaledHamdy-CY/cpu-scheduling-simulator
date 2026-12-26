import unittest
from process import Process
from algorithms import (fcfs, sjf_non_preemptive, srtf,
                        priority_non_preemptive, priority_preemptive, round_robin)


class SchedulingTests(unittest.TestCase):
    def setUp(self):
        self.sample = [Process("P1", 0, 5, 2), Process("P2", 1, 3, 1), Process("P3", 2, 1, 3)]

    def check_complete(self, function, *args):
        jobs, chart = function(self.sample, *args)
        self.assertEqual(len(jobs), 3)
        self.assertTrue(all(p.remaining_time == 0 for p in jobs))
        self.assertTrue(all(p.completion_time >= p.arrival_time + p.burst_time for p in jobs))
        self.assertTrue(all(p.turnaround_time == p.completion_time - p.arrival_time for p in jobs))
        self.assertTrue(all(p.waiting_time == p.turnaround_time - p.burst_time for p in jobs))
        self.assertTrue(all(p.response_time >= 0 for p in jobs))
        self.assertTrue(all(end > start for _, start, end in chart))
        return jobs, chart

    def test_all_six_algorithms_finish(self):
        for function, args in ((fcfs, ()), (sjf_non_preemptive, ()), (srtf, ()),
            (priority_non_preemptive, ()), (priority_preemptive, ()), (round_robin, (2,))):
            with self.subTest(algorithm=function.__name__):
                self.check_complete(function, *args)

    def test_fcfs_expected_without_overhead(self):
        jobs, chart = fcfs([Process("A", 0, 3, 1), Process("B", 2, 2, 1)])
        by_id = {p.pid: p for p in jobs}
        self.assertEqual(by_id["A"].completion_time, 3)
        self.assertEqual(by_id["B"].completion_time, 5)
        self.assertEqual(by_id["B"].waiting_time, 1)
        self.assertEqual(chart, [("A", 0, 3), ("B", 3, 5)])

    def test_idle_interval(self):
        _, chart = fcfs([Process("A", 4, 2, 1)])
        self.assertEqual(chart, [("IDLE", 0, 4), ("A", 4, 6)])

    def test_context_switch_included_in_timeline(self):
        jobs, chart = fcfs([Process("A", 0, 2, 1), Process("B", 0, 1, 1)], 2)
        self.assertEqual(chart, [("A", 0, 2), ("CS", 2, 4), ("B", 4, 5)])
        by_id = {p.pid: p for p in jobs}
        self.assertEqual(by_id["B"].waiting_time, 4)
        self.assertEqual(by_id["B"].response_time, 4)

    def test_no_context_switch_after_idle(self):
        _, chart = fcfs([Process("A", 0, 1, 1), Process("B", 5, 1, 1)], 3)
        self.assertNotIn("CS", [item[0] for item in chart])

    def test_round_robin_quantum_validation(self):
        with self.assertRaises(ValueError):
            round_robin(self.sample, 0)

    def test_context_switch_validation(self):
        with self.assertRaises(ValueError):
            fcfs(self.sample, -1)

    def test_single_process(self):
        jobs, chart = round_robin([Process("Only", 3, 5, 0)], 2, 4)
        self.assertEqual(jobs[0].completion_time, 8)
        self.assertEqual(chart, [("IDLE", 0, 3), ("Only", 3, 8)])

    def test_input_processes_are_not_modified(self):
        source = [Process("A", 0, 4, 1)]
        fcfs(source)
        self.assertEqual(source[0].remaining_time, 4)
        self.assertEqual(source[0].completion_time, 0)

    def test_same_arrival_and_equal_values(self):
        jobs, _ = sjf_non_preemptive([Process("A", 0, 2, 1), Process("B", 0, 2, 1)])
        self.assertEqual({p.pid for p in jobs}, {"A", "B"})
        self.assertEqual(max(p.completion_time for p in jobs), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
