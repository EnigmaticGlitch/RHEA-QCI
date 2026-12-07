# RHEA-QCI
Adaptive State Engine

ZADIEN LABS / RHEA-UCM RESEARCH


The best way to store a quantum calculation can change midstream

A classical computer simulated a 14-qubit circuit. By changing how it grouped the qubits as the calculation unfolded, it cut a key measure of storage complexity in half compared with the best possible fixed grouping order.

Why would order matter?

Imagine lining up people who need to pass messages to their partners. One seating plan works well while the partners stay the same. If the partnerships change, yesterday's ideal arrangement can leave important conversations stretching across the room. In the simulation, the qubits stayed in the same logical circuit. What moved was their place in the computer's description. The software stored the state as a chain of linked pieces. Each link had to carry enough information to preserve the relationships between the qubits on either side. The width of the widest link is called the peak bond dimension.

What happened over 140 operations?

How the computer arranged the qubits Widest link
One fixed order chosen for the finished state 64
Best single order for the entire calculation 32
Order updated as the calculation ran 16

The planner saw one operation at a time. An exact calculation showed that every fixed order needed a link at least 32 wide somewhere along the way. The finished state itself needed 16. 

The adaptive planner held to 16 at every completed step, reaching the best possible peak for this circuit in this representation.

How do we know it kept the quantum information?
A second simulator kept the full description. After every operation, the team compared all 16,384 amplitudes, the numbers whose sizes and phases determine quantum interference. Across more than 2.29 million comparisons, the largest difference was below one ten-quadrillionth. RHEA's reseal scaled the encoded state while preserving its direction. 

The graph-aware planner supplied the storage improvement. Finding the exact layouts took 344,064 evaluations, so a narrower link alone establishes neither a faster computation nor lower total memory use. The experiment demonstrates an advantage for adaptive storage on this circuit. Whether classical computers can efficiently reproduce every efficient quantum decision computation remains open.

*For now*
