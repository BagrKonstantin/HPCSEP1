site_configuration = {
    'systems': [
        {
            'name': 'aion',
            'descr': 'ULHPC Aion',
            'hostnames': [r'aion-.*'],
            'modules_system': 'lmod',
            'partitions': [
                {
                    'name': 'batch',
                    'scheduler': 'slurm',
                    'launcher': 'srun',
                    'environs': ['builtin'],
                    # Add e.g. '--account=<project>' here if needed
                    'access': ['--partition=batch', '--qos=normal'],
                },
            ],
        },
        {
            'name': 'iris',
            'descr': 'ULHPC Iris',
            'hostnames': [r'iris-.*'],
            'modules_system': 'lmod',
            'partitions': [
                {   
                    'name': 'batch',
                    'scheduler': 'slurm',
                    'launcher': 'srun',
                    'environs': ['builtin'],
                    # Add e.g. '--account=<project>' here if needed
                    'access': ['--partition=batch', '--qos=normal'],
                },
            ],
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
            'handlers_perflog': [],
        },
    ],
}
