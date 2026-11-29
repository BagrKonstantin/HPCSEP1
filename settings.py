site_configuration = {
    'systems': [
        {
            'name': 'aion',
            'descr': 'ULHPC Aion',
            'hostnames': [r'aion-.*'],
            'modules_system': 'lmod',
            'partitions': [
                {
                    'name': 'local',
                    'scheduler': 'local',
                    'launcher': 'local',
                    'environs': ['builtin'],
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
                    'name': 'local',
                    'scheduler': 'local',
                    'launcher': 'local',
                    'environs': ['builtin'],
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
