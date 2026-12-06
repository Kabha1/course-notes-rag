# Operating Systems: Processes and Threads (sample notes)

A process is a program in execution. Each process has its own address space: code, data, heap and stack.
The operating system keeps information about each process in a Process Control Block (PCB), including
its state, program counter, registers and open files.

A process moves between states: new, ready, running, waiting (blocked) and terminated. The scheduler
picks which ready process runs next on the CPU.

A thread is a unit of execution inside a process. Threads of the same process share the address space,
heap and open files, but each thread has its own stack, registers and program counter. Creating and
switching threads is cheaper than creating and switching processes.

A context switch saves the state of the running process or thread and loads the state of the next one.
Context switches cost time, so too many of them reduce performance.

Common scheduling algorithms: First-Come First-Served (FCFS), Shortest Job First (SJF), Round Robin (RR)
with a time quantum, and priority scheduling. Round Robin gives every process a fair share of the CPU.

A race condition happens when two threads access shared data at the same time and the result depends on
the order. A mutex (lock) makes sure only one thread enters the critical section at a time.
A deadlock happens when processes wait for each other forever. The four Coffman conditions are mutual
exclusion, hold and wait, no preemption and circular wait.
