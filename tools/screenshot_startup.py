"""Wait for an observed task-owned native launcher/game window before input."""
import time


def startup_window(rows, pid):
    matches = [r for r in rows if r.get('kCGWindowOwnerPID') == pid and
               r.get('kCGWindowName') in ('Helltaker Configuration', 'Helltaker') and
               r.get('kCGWindowLayer') == 0 and r.get('kCGWindowBounds', {}).get('Width', 0) > 100]
    return matches[0]['kCGWindowName'] if len(matches) == 1 else None


def wait_startup_window(poll, pid, record, *, timeout=25, monotonic=time.monotonic, sleep=time.sleep):
    start = monotonic()
    observations = []
    while True:
        rows = poll()
        name = startup_window(rows, pid)
        observations.append({'elapsedSeconds': round(monotonic()-start, 3), 'windows': rows,
                             'uniqueExpectedWindow': name})
        record(observations)
        if name:
            return name
        if monotonic()-start >= timeout:
            raise RuntimeError('Task-owned configuration/game window registration timeout; no input sent')
        sleep(.1)
