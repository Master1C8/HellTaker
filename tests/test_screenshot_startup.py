import unittest
from tools.screenshot_startup import startup_window, wait_startup_window


def window(pid=123, name='Helltaker Configuration'):
    return {'kCGWindowOwnerPID':pid, 'kCGWindowName':name,
            'kCGWindowLayer':0, 'kCGWindowBounds':{'Width':482}}


class ScreenshotStartupTests(unittest.TestCase):
    def test_registered_pid_without_window_waits_for_observed_configuration(self):
        samples=iter([[], [], [window()]])
        now=[0.0];receipts=[]
        def sleep(seconds):now[0]+=seconds
        found=wait_startup_window(lambda:next(samples),123,receipts.append,
                                  monotonic=lambda:now[0],sleep=sleep)
        self.assertEqual(found,'Helltaker Configuration')
        self.assertEqual(len(receipts[-1]),3)

    def test_same_title_from_other_pid_is_not_actionable(self):
        self.assertIsNone(startup_window([window(pid=456)],123))
        self.assertEqual(startup_window([window(name='Helltaker')],123),'Helltaker')
        self.assertIsNone(startup_window([window(),window(name='Helltaker')],123))

    def test_missing_window_times_out_for_registration_reason(self):
        now=[0.0]
        def sleep(seconds):now[0]+=seconds
        with self.assertRaisesRegex(RuntimeError,'window registration timeout; no input sent'):
            wait_startup_window(lambda:[],123,lambda _:None,timeout=.2,
                                monotonic=lambda:now[0],sleep=sleep)
