Objective
---------

The goal of this project is to create **ReFrame regression tests** that measure **intra-node** and **inter-node latency and bandwidth** using the **OSU Micro-Benchmarks (OMB)** suite.  
These benchmarks are designed to evaluate the communication performance of a cluster for various parallel programming frameworks.  
This project focuses specifically on **MPI communication primitives**.

Test Design
-----------

The two main OSU Micro-Benchmarks that evaluate communication latency and bandwidth are:

*   `osu_latency`
*   `osu_bw`

By default, these benchmarks test system performance for messages of various lengths, since message size affects both latency and throughput.  
More details can be found in the [MPI test documentation](https://mvapich.cse.ohio-state.edu/static/media/mvapich/README-OMB.txt).

To interpret the results meaningfully, consider the **system architecture**. Broadly, the following scenarios can be distinguished:

*   Both processes run on the **same NUMA node**.
*   Both processes run on the **same physical socket** but on **different NUMA nodes**.
*   Both processes run on the **same compute node** but on **different sockets**.
*   The two processes run on **different nodes**.

You can obtain information about the system’s topology using the `system/hwloc` module.

Compilation
-----------

There are several ways to obtain the OSU Micro-Benchmark executables.  
Each method corresponds to one of the supported installation approaches for applications linking with **OpenMPI** on the ULHPC clusters.

Your tests should cover the following three cases:

1.  **Local Compilation (Generic)**  
    \- Compile from source within a ReFrame _generic compilation-only_ test.  
    \- Link using the modules available on ULHPC clusters. - Use the **foss/2025a** toolchain available in the development environment `env/testing/2025a`.

2.  **EasyBuild Compilation**  
    \- Compile using EasyBuild within a ReFrame _EasyBuild compilation-only_ test.  
    \- Link using the modules available on ULHPC clusters. - Use the **foss/2025a** toolchain available in the development environment `env/testing/2025a`.

3.  **Existing module**  
    \- Load prebuilt OSU binaries from the production environment (automatically loaded, `env/testing/2025a`).


Use **OSU Micro-Benchmarks version 7.5** in all cases.

Project Objectives
------------------

Create a **set of regression tests** for measuring bandwidth and latency between pairs of processes.

Specific tasks:

*   Explore the output of `hwloc` and design sensible communication tests between pairs of processes placed in different system locations (e.g., different cores, NUMA nodes, or sockets).  
    Focus first on **single-node benchmarks**.
*   Implement the ReFrame tests for **all binary sourcing methods** (compiled, EasyBuild, and software set modules).
*   Run the tests on both **Iris** (regular CPU nodes only) and **Aion** clusters.
*   Extract **reference performance values** for each cluster, test, and binary source.

> The purpose of regression tests is to detect **performance variations** in the cluster — for example, due to driver updates, network firmware changes, or MPI recompilations with new flags.

For consistency, use a **single message size per test**:

Test

Message Size

Typical Aion Result

`osu_latency`

8192 bytes

~2.3 µs (intra-node) / ~3.9 µs (inter-node)

`osu_bw`

1 MiB (1 048 576 bytes)

~12 000 MB/s

Deliverables
------------

*   **Well-documented ReFrame test scripts**, covering all configurations.
*   All scripts and documentation must be in a Git repository. 
*   Provide clear instructions to reproduce the results. Note: the teachers will attempt to reproduce your results so the simpler it is, the better for your final grade.
*   **Performance analysis report**
*   Include graphs and explanations for test selection and reference performance values.
*   Justify why these values are expected to remain stable, except in known cases (e.g., network library updates).
*   **Final evaluation session participation**.

Evaluation Session - Dec 7th and Dec 14th
-----------------------------------------

The final evaluation consists of a **15-minute session** and a reproducibility test performed

1.  **Presentation (10 min max)**  
    \- Concise overview of your approach, methodology, results, and key takeaways.

2.  **Questions from the teachers (5 min max)**


* * *

References
----------

1.  [OSU Micro-Benchmarks documentation](https://mvapich.cse.ohio-state.edu/static/media/mvapich/README-OMB.txt)

Last modified: Monday, 2 November 2026, 11:30 AM