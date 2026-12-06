"""
Run part of the OSU Micro-Benchmarks (OMB) ReFrame tests (single node).

For every binary source (generic / EasyBuild / existing module) and every
process placement, run:
  * osu_latency, 8192 bytes
  * osu_bw,      1 MiB

Needs osu_build.py in the same directory. Run with:
    export PYTHONPATH=$PWD:$PYTHONPATH
"""
import os

import reframe as rfm
import reframe.utility.sanity as sn

from osu_build import (OSUBuildGeneric, OSUBuildEasyBuild,
                       OSUExistingModule)

LAT_SIZE = 8192
BW_SIZE = 1048576

# ---------------------------------------------------------------------------
# Process placements: two logical core ids per scenario, per system.
# VERIFY these on a compute node with:   lscpu -e=CPU,NODE,SOCKET,CORE
#   (or lstopo-no-graphics --no-io after `module load system/hwloc`)
# Aion : 2 sockets x 64 cores; 4 NUMA nodes per socket (16 cores each, e.g.
#        NUMA 0 = cores 0-15, NUMA 1 = 16-31, ..., NUMA 4 = 64-79); every NUMA
#        node has 4 L3 caches shared by 4 cores each (cores 0-3, 4-7, ...).
#        (verified with lscpu / lstopo --whole-system on a compute node)
# Iris : 2 sockets x 14 cores, 1 NUMA node per socket, so "same NUMA" and
#        "same socket" are the same thing and only 'same_numa' and
#        'cross_socket' make sense. Core numbering on Iris may be interleaved
#        between the sockets: check it before trusting the ids below.
# ---------------------------------------------------------------------------
PLACEMENTS = {
    'aion': {
        'same_l3':      (0, 1),    # same L3 cache (cores 0-3)
        'same_numa':    (0, 4),    # NUMA 0, different L3
        'same_socket':  (0, 16),   # socket 0, NUMA 0 and NUMA 1
        'cross_socket': (0, 64),   # socket 0 and socket 1
    },
    'iris': {
        'same_numa':    (0, 2),    # same socket (same NUMA)
        'cross_socket': (0, 1),    # socket 0 and socket 1
    },
}

# Expected number of NUMA nodes per compute node. A node with a different NUMA
# configuration (e.g. another NPS setting) changes which cores are "local" to
# each other, so the placements would no longer mean the same thing: such a
# node fails the sanity check with an explicit message.
EXPECTED_NUMA_NODES = {'aion': 8, 'iris': 2}

# Cores per node: each job reserves the whole node (2 tasks x cores/2), so that
# `srun --cpu-bind=map_cpu` may pin the ranks on *any* core of the node.
CORES_PER_NODE = {'aion': 128, 'iris': 28}


def _as_module_dict(m):
    return m if isinstance(m, dict) else {'name': m, 'collection': False,
                                          'path': None}


# ---------------------------------------------------------------------------
# Reference values, filled in after measuring:
#   (partition, source, placement) -> {'latency' | 'bandwidth': (ref, lower, upper)}
# lower/upper are relative thresholds, e.g. (2.3, -0.1, 0.2) accepts
# -10% / +20%. Missing entries disable the check (the value is just logged).
# ---------------------------------------------------------------------------
# Aion, measured 2026-12-01: mean of 5 repeats per source/placement.
# Values: (latency_us, bandwidth_MBps).

_AION = {
    'generic': {
        'same_l3':      (0.58, 14408),
        'same_numa':    (2.27, 11433),
        'same_socket':  (2.33, 11568),
        'cross_socket': (3.77, 9468),
        'cross_node':   (4.80, 12325),
    },
    'easybuild': {
        'same_l3':      (0.59, 15124),
        'same_numa':    (2.25, 12882),
        'same_socket':  (2.33, 13001),
        'cross_socket': (3.79, 9425),
        'cross_node':   (4.71, 12326),
    },
    'module': {
        'same_l3':      (0.59, 14269),
        'same_numa':    (2.26, 11416),
        'same_socket':  (2.35, 11470),
        'cross_socket': (3.78, 9412),
        'cross_node':   (4.58, 12326),
    },
}

# Iris, measured 2026-12-05: mean of 5 repeats per source/placement.
# Values: (latency_us, bandwidth_MBps).
# Note: 'same_l3' and 'same_socket' are skipped on Iris (1 NUMA node per socket).
_IRIS = {
    'generic': {
        'same_numa':    (1.84, 16594),  
        'cross_socket': (3.76, 16425),
        'cross_node':   (4.13, 11994),
    },
    'easybuild': {
        'same_numa':    (1.82, 16596),
        'cross_socket': (3.66, 16646),
        'cross_node':   (3.88, 12121),
    },
    'module': {
        'same_numa':    (1.81, 16513),
        'cross_socket': (3.65, 17058),
        'cross_node':   (3.89, 12109),
    },
}

REFERENCES = {}
for _sys_part, _data in [('aion:batch', _AION), ('iris:batch', _IRIS)]:
    for _src, _places in _data.items():
        for _place, (_lat, _bw) in _places.items():
            REFERENCES[(_sys_part, _src, _place)] = {
                'latency':   (_lat, -0.2, 0.1),
                'bandwidth': (_bw, -0.1, 0.2),
            }

class OSURunBase(rfm.RunOnlyRegressionTest):
    """Common environment, binary resolution, topology check, and references."""
    valid_systems = ['aion:batch', 'iris:batch']
    valid_prog_environs = ['builtin']
    exclusive_access = True
    time_limit = '10m'
    maintainers = ['your.name@uni.lu']

    source = variable(str, value='')      # set by the concrete classes: generic / easybuild / module
    binary = variable(str, value='')      # osu_latency / osu_bw
    metric = variable(str, value='')      # latency / bandwidth
    unit = variable(str, value='')

    @run_after('setup')
    def configure_common(self):
        osu = self.osu_build              # fixture, defined in subclasses

        # Binaries + environment
        mods = list(osu.modules_to_load)
        if any(isinstance(m, dict) for m in mods):
            # ReFrame refuses lists mixing str and dict entries
            mods = [_as_module_dict(m) for m in mods]
        self.modules = mods
        pt2pt_dir = osu.pt2pt_dir
        self.executable = (os.path.join(pt2pt_dir, self.binary)
                           if pt2pt_dir else self.binary)

        # Record the node's NUMA layout in the job output (checked in sanity)
        self.prerun_cmds = ['hostname',
                            'lscpu | grep -E "^NUMA node\\(s\\)"']

    #    Placement
    #    cores = PLACEMENTS.get(self.current_system.name, {}).get(
    #        self.placement)
    #    self.skip_if(cores is None,
    #                 f'placement {self.placement!r} not defined on '
    #                 f'{self.current_system.name}')
    #    ncores = CORES_PER_NODE[self.current_system.name]
    #    self.job.options += [f'--cpus-per-task={ncores // 2}']
    #    self.job.launcher.options = [
    #        f'--cpu-bind=map_cpu:{cores[0]},{cores[1]}'
    #    ]

        # Reference values
        key = (self.current_partition.fullname, self.source, self.placement)
        ref = REFERENCES.get(key, {}).get(self.metric)
        if ref is None:
            ref = (0, None, None)
        self.reference = {
            self.current_partition.fullname: {
                self.metric: (*ref, self.unit)
            }
        }

    def assert_topology(self):
        """Fail clearly if the node has an unexpected NUMA layout."""
        n = EXPECTED_NUMA_NODES.get(self.current_system.name)
        if n is None:
            return sn.assert_true(True)
        return sn.assert_found(
            rf'^NUMA node\(s\):\s+{n}\s*$', self.stdout,
            msg=f'node does not have {n} NUMA nodes '
                f'(different NPS/NUMA setting?)'
        )

    @run_before('run')
    def configure_iris_pmix(self):
        if self.current_system.name == 'iris':
            self.env_vars['PMIX_MCA_gds'] = 'hash'
            self.job.launcher.options += ['--mpi=pmix']


class OSUIntraNodeBase(OSURunBase):
    """2 MPI ranks on 1 node, pinned to specific cores."""
    num_tasks = 2
    num_tasks_per_node = 2
    placement = parameter(['same_l3', 'same_numa', 'same_socket',
                           'cross_socket'])

    @run_after('setup')
    def configure_intra_placement(self):
        cores = PLACEMENTS.get(self.current_system.name, {}).get(
            self.placement)
        self.skip_if(cores is None,
                     f'placement {self.placement!r} not defined on '
                     f'{self.current_system.name}')
        ncores = CORES_PER_NODE[self.current_system.name]
        self.job.options += [f'--cpus-per-task={ncores // 2}']
        self.job.launcher.options = [
            f'--cpu-bind=map_cpu:{cores[0]},{cores[1]}'
        ]

class OSUCrossNodeBase(OSURunBase):
    """2 MPI ranks across 2 separate nodes (1 rank per node on Core 0)."""
    num_tasks = 2
    num_tasks_per_node = 1
    placement = parameter(['cross_node'])

    @run_after('setup')
    def configure_inter_placement(self):
        ncores = CORES_PER_NODE[self.current_system.name]
        self.job.options += [f'--cpus-per-task={ncores}']
        self.job.launcher.options = ['--cpu-bind=map_cpu:0']        


class OSULatencyMixin(rfm.RegressionMixin):
    @run_after('init')
    def setup_latency(self):
        self.descr = f'osu_latency, {LAT_SIZE} B'
        self.binary = 'osu_latency'
        self.metric = 'latency'
        self.unit = 'us'
        self.tags |= {'osu', 'latency'}
        self.executable_opts = ['-m', f'{LAT_SIZE}:{LAT_SIZE}']

    @sanity_function
    def assert_result(self):
        return sn.all([
            self.assert_topology(),
            sn.assert_found(rf'^{LAT_SIZE}\s+\S+', self.stdout),
        ])

    @performance_function('us', perf_key='latency')
    def extract_latency(self):
        return sn.extractsingle(rf'^{LAT_SIZE}\s+(\S+)', self.stdout, 1, float)


class OSUBandwidthMixin(rfm.RegressionMixin):
    @run_after('init')
    def setup_bandwidth(self):
        self.descr = f'osu_bw, {BW_SIZE} B'
        self.binary = 'osu_bw'
        self.metric = 'bandwidth'
        self.unit = 'MB/s'
        self.tags |= {'osu', 'bandwidth'}
        self.executable_opts = ['-m', f'{BW_SIZE}:{BW_SIZE}']

    @sanity_function
    def assert_result(self):
        return sn.all([
            self.assert_topology(),
            sn.assert_found(rf'^{BW_SIZE}\s+\S+', self.stdout),
        ])

    @performance_function('MB/s', perf_key='bandwidth')
    def extract_bandwidth(self):
        return sn.extractsingle(rf'^{BW_SIZE}\s+(\S+)', self.stdout, 1, float)


# --------------------------- Intra-node concrete tests --------------------------------
@rfm.simple_test
class OSULatencyGeneric(OSUIntraNodeBase, OSULatencyMixin):
    source = 'generic'
    osu_build = fixture(OSUBuildGeneric, scope='environment')


@rfm.simple_test
class OSULatencyEasyBuild(OSUIntraNodeBase, OSULatencyMixin):
    source = 'easybuild'
    osu_build = fixture(OSUBuildEasyBuild, scope='environment')


@rfm.simple_test
class OSULatencyModule(OSUIntraNodeBase, OSULatencyMixin):
    source = 'module'
    osu_build = fixture(OSUExistingModule, scope='environment')


@rfm.simple_test
class OSUBandwidthGeneric(OSUIntraNodeBase, OSUBandwidthMixin):
    source = 'generic'
    osu_build = fixture(OSUBuildGeneric, scope='environment')


@rfm.simple_test
class OSUBandwidthEasyBuild(OSUIntraNodeBase, OSUBandwidthMixin):
    source = 'easybuild'
    osu_build = fixture(OSUBuildEasyBuild, scope='environment')


@rfm.simple_test
class OSUBandwidthModule(OSUIntraNodeBase, OSUBandwidthMixin):
    source = 'module'
    osu_build = fixture(OSUExistingModule, scope='environment')


# --------------------------- Inter-node concrete tests --------------------------------

@rfm.simple_test
class OSULatencyCrossNodeGeneric(OSUCrossNodeBase, OSULatencyMixin):
    source = 'generic'
    osu_build = fixture(OSUBuildGeneric, scope='environment')


@rfm.simple_test
class OSULatencyCrossNodeEasyBuild(OSUCrossNodeBase, OSULatencyMixin):
    source = 'easybuild'
    osu_build = fixture(OSUBuildEasyBuild, scope='environment')


@rfm.simple_test
class OSULatencyCrossNodeModule(OSUCrossNodeBase, OSULatencyMixin):
    source = 'module'
    osu_build = fixture(OSUExistingModule, scope='environment')


@rfm.simple_test
class OSUBandwidthCrossNodeGeneric(OSUCrossNodeBase, OSUBandwidthMixin):
    source = 'generic'
    osu_build = fixture(OSUBuildGeneric, scope='environment')


@rfm.simple_test
class OSUBandwidthCrossNodeEasyBuild(OSUCrossNodeBase, OSUBandwidthMixin):
    source = 'easybuild'
    osu_build = fixture(OSUBuildEasyBuild, scope='environment')


@rfm.simple_test
class OSUBandwidthCrossNodeModule(OSUCrossNodeBase, OSUBandwidthMixin):
    source = 'module'
    osu_build = fixture(OSUExistingModule, scope='environment')