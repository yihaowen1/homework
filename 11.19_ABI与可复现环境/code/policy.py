def parse_runtime(spec):
    """TASK-1A: teaching runtime spec:str -> (os_arch:str, python_tag:str, abi_tag:str).

    Format 'os_arch|python_tag|abi_tag', e.g. 'linux_x86_64|cp39|cp39'.
    Strip surrounding whitespace; also strip each field.
    Reject empty or malformed specs (wrong number of fields, empty field)
    with ValueError. No filesystem or network I/O.
    """
    if not isinstance(spec, str) or not spec.strip():
        raise ValueError('runtime spec must not be empty')

    fields = [field.strip() for field in spec.strip().split('|')]
    if len(fields) != 3 or any(not field for field in fields):
        raise ValueError('runtime spec must contain three non-empty fields')
    return tuple(fields)


def classify_compatibility(artifact, host):
    """TASK-1B: artifact:dict, host:dict -> one of
    'compatible' | 'abi-mismatch' | 'missing-library' | 'env-missing'.

    Check in this exact order:
    1) If artifact os_arch or python_tag or abi_tag != host counterparts
       -> 'abi-mismatch'
    2) Else if any name in artifact['libs'] is absent from host['libs']
       -> 'missing-library'
    3) Else if any key in artifact['env'] is missing from host['env']
       or has an empty string value there -> 'env-missing'
    4) Else 'compatible'

    Teaching classifier, not a complete security/loader model.
    Pure function, no I/O.
    """
    for key in ('os_arch', 'python_tag', 'abi_tag'):
        if artifact[key] != host[key]:
            return 'abi-mismatch'

    if any(name not in host['libs'] for name in artifact['libs']):
        return 'missing-library'

    if any(key not in host['env'] or host['env'][key] == ''
           for key in artifact['env']):
        return 'env-missing'

    return 'compatible'
