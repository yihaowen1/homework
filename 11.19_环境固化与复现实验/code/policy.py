def build_lock(spec):
    """TASK-2A: teaching lock spec:str -> dict with
    os_arch, python_tag, abi_tag, libs, env.

    Format:
    os_arch|python_tag|abi_tag;lib=version,lib=version;KEY=value,KEY=value
    Example:
    linux_x86_64|cp39|cp39;libc.so.6=2.31,libvision.so.1=1.4.0;MODEL_HOME=/opt/models

    Strip surrounding whitespace of the whole spec and of each field.
    There must be exactly three semicolon-separated sections.
    Section 1 must have exactly three non-empty pipe fields.
    Sections 2 and 3 must each contain at least one name=value pair.
    Split each pair on the first '='. Names and values must be non-empty
    after strip. Duplicate library names or environment keys raise ValueError.
    Empty environment values are not usable and must raise ValueError.
    Reject malformed specs with ValueError. No filesystem or network I/O.
    """
    if not isinstance(spec, str) or not spec.strip():
        raise ValueError('lock spec must not be empty')

    sections = [section.strip() for section in spec.strip().split(';')]
    if len(sections) != 3:
        raise ValueError('lock spec must have three sections')

    runtime = [field.strip() for field in sections[0].split('|')]
    if len(runtime) != 3 or any(not field for field in runtime):
        raise ValueError('runtime section must have three fields')

    def parse_pairs(section, label):
        if not section:
            raise ValueError('%s section must not be empty' % label)
        result = {}
        for item in section.split(','):
            if '=' not in item:
                raise ValueError('each %s item needs a name and value' % label)
            name, value = (part.strip() for part in item.split('=', 1))
            if not name or not value:
                raise ValueError('%s names and values must not be empty' % label)
            if name in result:
                raise ValueError('duplicate %s name: %s' % (label, name))
            result[name] = value
        return result

    libs = parse_pairs(sections[1], 'library')
    env = parse_pairs(sections[2], 'environment')
    return {
        'os_arch': runtime[0],
        'python_tag': runtime[1],
        'abi_tag': runtime[2],
        'libs': libs,
        'env': env,
    }


def classify_reproduction(lock, candidate):
    """TASK-2B: lock:dict, candidate:dict -> one of
    'lock-mismatch' | 'host-drift' | 'isolation-missing' | 'reproduced'.

    Check in this exact order:
    1) If candidate os_arch or python_tag or abi_tag != lock counterparts,
       or set(lock libs names) != set(candidate libs names),
       or set(lock env keys) != set(candidate env keys)
       -> 'lock-mismatch'
    2) Else if any library version differs, or any environment value differs,
       or either side has an empty-string environment value
       -> 'host-drift'
    3) Else if candidate isolation != 'isolated'
       or leaked_host_paths is a non-empty list
       -> 'isolation-missing'
    4) Else 'reproduced'

    Teaching classifier, not a real container runtime or loader.
    Pure function, no I/O. Use exact string comparison.
    """
    for key in ('os_arch', 'python_tag', 'abi_tag'):
        if candidate[key] != lock[key]:
            return 'lock-mismatch'

    if set(lock['libs']) != set(candidate['libs']):
        return 'lock-mismatch'
    if set(lock['env']) != set(candidate['env']):
        return 'lock-mismatch'

    if any(lock['libs'][name] != candidate['libs'][name]
           for name in lock['libs']):
        return 'host-drift'
    if any(lock['env'][key] != candidate['env'][key]
           for key in lock['env']):
        return 'host-drift'
    if any(value == '' for value in lock['env'].values()):
        return 'host-drift'
    if any(value == '' for value in candidate['env'].values()):
        return 'host-drift'

    if (candidate.get('isolation') != 'isolated'
            or candidate.get('leaked_host_paths', [])):
        return 'isolation-missing'
    return 'reproduced'
