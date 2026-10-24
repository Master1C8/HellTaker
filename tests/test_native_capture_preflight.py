import unittest
from unittest.mock import patch

from tools.native_capture_preflight import inspect_console, require_interactive_console


class NativeCapturePreflightTests(unittest.TestCase):
    def registry(self, locked):
        return {'IOConsoleLocked': locked, 'IOConsoleUsers': [
            {'kCGSSessionOnConsoleKey': True, 'CGSSessionScreenIsLocked': locked}]}

    def test_matching_unlocked_console_passes(self):
        for registry in (self.registry(False), [self.registry(False)]):
            with self.subTest(registry=registry):
                state = inspect_console(registry)
                with patch('tools.native_capture_preflight.console_state', return_value=state):
                    self.assertFalse(require_interactive_console()['screenLocked'])

    def test_same_console_locked_rejects_for_lock_reason(self):
        state = inspect_console(self.registry(True))
        with patch('tools.native_capture_preflight.console_state', return_value=state):
            with self.assertRaisesRegex(ValueError, 'Mac screen is locked'):
                require_interactive_console()

    def test_conflicting_lock_indicators_reject(self):
        registry = self.registry(False)
        registry['IOConsoleLocked'] = True
        self.assertTrue(inspect_console(registry)['screenLocked'])

    def test_missing_lock_or_active_console_does_not_pass(self):
        for registry in ({}, {'IOConsoleLocked': False},
                         {'IOConsoleUsers': [{'kCGSSessionOnConsoleKey': True}]},
                         {'IOConsoleLocked': False, 'IOConsoleUsers': ['unexpected']}):
            with self.subTest(registry=registry):
                with self.assertRaisesRegex(ValueError, 'Interactive console state unavailable'):
                    inspect_console(registry)
