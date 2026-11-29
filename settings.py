"""
ReFrame configuration for the OSU Micro-Benchmarks tests (Aion and Iris).

Environment variables (all optional):
  OSU_PERFLOG_DIR   Directory where performance logs are written
                    (default: ./perflogs).
"""
import os

PERFLOG_DIR = os.environ.get('OSU_PERFLOG_DIR', 'perflogs')

ACCESS = ['--partition=batch', '--qos=normal']


def _partition():
    return {
        'name': 'batch',
        'scheduler': 'slurm',
        'launcher': 'srun',
        'environs': ['builtin'],
        'access': list(ACCESS),
    }


# One line per test, fields separated by '|'. ReFrame writes a header line
# with the column names into every log file.
# The performance variables go last: %(check_perfvalues)s is expanded by
# ReFrame using PERFVAR_FORMAT, once per performance variable (each of our
# tests has exactly one: latency or bandwidth).
PERFLOG_FORMAT = '|'.join([
    '%(check_job_completion_time)s',
    '%(check_system)s',
    '%(check_partition)s',
    '%(check_name)s',
    '%(check_source)s',        # generic | easybuild | module
    '%(check_placement)s',     # same_l3 | same_numa | same_socket | ...
    '%(check_job_nodelist)s',
    '%(check_result)s',        # pass | fail
    '%(check_perfvalues)s',
])
PERFVAR_FORMAT = '|'.join([
    '%(check_perf_var)s',      # latency | bandwidth
    '%(check_perf_value)s',
    '%(check_perf_unit)s',
    '%(check_perf_ref)s',
    '%(check_perf_lower_thres)s',
    '%(check_perf_upper_thres)s',
])

site_configuration = {
    'systems': [
        {
            'name': 'aion',
            'descr': 'ULHPC Aion',
            'hostnames': [r'aion-.*'],
            'modules_system': 'lmod',
            'partitions': [_partition()],
        },
        {
            'name': 'iris',
            'descr': 'ULHPC Iris',
            'hostnames': [r'iris-.*'],
            'modules_system': 'lmod',
            'partitions': [_partition()],
        },
    ],
    'logging': [
        {
            'handlers': [
                {
                    'type': 'stream',
                    'name': 'stdout',
                    'level': 'info',
                    'format': '%(message)s',
                },
            ],
            'handlers_perflog': [
                {
                    'type': 'filelog',
                    'basedir': PERFLOG_DIR,
                    'prefix': '%(check_system)s/%(check_partition)s',
                    'level': 'info',
                    'format': PERFLOG_FORMAT,
                    'format_perfvars': PERFVAR_FORMAT,
                    'append': True,
                },
            ],
        },
    ],
}
