import re


def range_headers(offset):
    """TASK-2A: offset:int >=0 in bytes -> dict[str,str].
    Always identity. At zero omit Range; otherwise bytes=n-.
    Negative offset raises ValueError. See 学生任务书.
    """
    if offset < 0:
        raise ValueError('offset must be non-negative')

    headers = {'Accept-Encoding': 'identity'}
    if offset > 0:
        headers['Range'] = 'bytes=%d-' % offset
    return headers

def write_mode(status,headers,offset):
    """TASK-2B: status:int, standard-case headers:dict, offset:int -> wb/ab.
    Malformed/unsafe/negative -> ValueError. Single suffix range only.
    Legal 206 at offset=0 -> wb; at positive offset -> ab.
    All range checks are specified in 学生任务书.
    """
    if offset < 0:
        raise ValueError('offset must be non-negative')

    if status == 200:
        return 'wb'
    if status != 206:
        raise ValueError('unexpected status: %s' % status)

    content_range = headers.get('Content-Range')
    content_length = headers.get('Content-Length')
    if content_range is None or content_length is None:
        raise ValueError('missing range headers')

    match = re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)', content_range.strip())
    if match is None:
        raise ValueError('invalid Content-Range')

    start, end, total = (int(value) for value in match.groups())
    if start != offset or not (0 <= start <= end < total):
        raise ValueError('range does not match offset')
    if end != total - 1:
        raise ValueError('range is not an open-ended suffix')
    if int(content_length) != end - start + 1:
        raise ValueError('Content-Length does not match range')

    return 'ab' if offset > 0 else 'wb'
