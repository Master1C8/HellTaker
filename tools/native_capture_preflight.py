"""Read macOS console availability before any foreground capture mutation."""
import json
import plistlib
import subprocess


def inspect_console(registry):
    roots = registry if isinstance(registry, list) else [registry]
    locks = []
    active = False
    for root in roots:
        if not isinstance(root, dict):
            continue
        if isinstance(root.get('IOConsoleLocked'), bool):
            locks.append(root['IOConsoleLocked'])
        for session in root.get('IOConsoleUsers', []):
            if not isinstance(session, dict) or session.get('kCGSSessionOnConsoleKey') is not True:
                continue
            active = True
            if isinstance(session.get('CGSSessionScreenIsLocked'), bool):
                locks.append(session['CGSSessionScreenIsLocked'])
    if not active or not locks:
        raise ValueError('Interactive console state unavailable; capture refused before mutation')
    return {'screenLocked': any(locks), 'activeConsole': active,
            'source': 'IORegistry Root console lock and active console session'}


def console_state():
    raw = subprocess.check_output(['/usr/sbin/ioreg', '-n', 'Root', '-d', '1', '-a'], timeout=10)
    return inspect_console(plistlib.loads(raw))


def require_interactive_console():
    state = console_state()
    if state['screenLocked']:
        raise ValueError('Mac screen is locked; unlock it before capture. No preview mutation or game launch performed')
    return state


if __name__ == '__main__':
    state = console_state()
    print(json.dumps(state))
    raise SystemExit(2 if state['screenLocked'] else 0)
