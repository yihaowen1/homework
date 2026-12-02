from urllib.parse import urlsplit


def parse_target(url):
    """TASK-1A: http URL:str -> (host:str, port:int, request_target:str).
    Default port=80, path=/; keep query; omit fragment. Reject non-http
    scheme or missing hostname with ValueError. No network I/O here.
    """
    parts = urlsplit(url)
    if parts.scheme.lower() != 'http' or not parts.hostname:
        raise ValueError('only http URLs with a hostname are supported')

    port = parts.port if parts.port is not None else 80
    request_target = parts.path or '/'
    if parts.query:
        request_target += '?' + parts.query

    return parts.hostname, port, request_target

def classify_response(status,headers):
    """TASK-1B: int, dict[str,str] -> full/partial/error.
    200 full; 206 + Content-Range partial; all other cases error.
    This is a teaching classifier, not complete integrity validation.
    """
    if status == 200:
        return 'full'
    if status == 206 and 'Content-Range' in headers:
        return 'partial'
    return 'error'
