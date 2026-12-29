# Operating Systems — CPU Scheduling & Deadlocks
Semester 4 | Notezy Study Notes

## 1. Process States
New -> Ready -> Running -> Waiting/Blocked -> Terminated.

## 2. CPU Scheduling Algorithms
- FCFS: Simple, non-preemptive, prone to convoy effect.
- SJF: Optimal average waiting time, may cause starvation.
- Round Robin: Preemptive with fixed time quantum; fair for time-sharing systems.
- Priority Scheduling: Aging solves starvation of low-priority processes.

## 3. Coffman Conditions for Deadlock
1. Mutual Exclusion
2. Hold and Wait
3. No Preemption
4. Circular Wait

Break any one condition to prevent deadlock. Banker's Algorithm checks for a safe sequence before granting resources.

## 4. Memory Management
- Paging avoids external fragmentation; page size equals frame size.
- Thrashing occurs when a process spends more time swapping pages than executing.
