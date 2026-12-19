"""Unit tests for signal_utils module."""

import os
import signal
import unittest
from unittest import mock

import signal_utils
from signal_utils import (
    alarm,
    get_handler,
    get_signal_name,
    getitimer,
    interrupt_handler,
    is_valid_signal,
    pause,
    pidfd_send_signal,
    pthread_kill,
    pthread_sigmask,
    raise_signal,
    register_handler,
    register_int_handler,
    register_term_handler,
    set_handler,
    set_wakeup_fd,
    setitimer,
    siginterrupt,
    signal_info,
    signal_names,
    signal_strsignal,
    sigpending,
    sigtimedwait,
    sigwait,
    sigwaitinfo,
    suspend_handler,
    unregister_handler,
)

# Use SIGUSR1 when available (POSIX), otherwise fall back to SIGINT so the
# tests run on platforms with a reduced signal set.
_TEST_SIGNAL = signal.SIGUSR1 if hasattr(signal, "SIGUSR1") else signal.SIGINT


class TestSignalUtils(unittest.TestCase):
    def test_is_valid_signal(self):
        self.assertTrue(is_valid_signal(signal.SIGINT))
        self.assertFalse(is_valid_signal("SIGINT"))
        self.assertFalse(is_valid_signal(999999))
        self.assertFalse(is_valid_signal(None))

    def test_get_signal_name(self):
        self.assertEqual(get_signal_name(signal.SIGINT), "SIGINT")
        with self.assertRaises(TypeError):
            get_signal_name("SIGINT")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            get_signal_name(999999)

    def test_signal_names(self):
        names = signal_names()
        self.assertIsInstance(names, list)
        self.assertIn("SIGINT", names)
        self.assertEqual(names, sorted(names))

    def test_get_handler(self):
        # The handler may have been altered by earlier tests in the same
        # process; compare against the live signal module instead of a
        # hardcoded set.
        self.assertEqual(get_handler(signal.SIGINT), signal.getsignal(signal.SIGINT))

    def test_set_handler_round_trip(self):
        original = signal.getsignal(_TEST_SIGNAL)
        try:
            set_handler(_TEST_SIGNAL, suspend_handler)
            self.assertIs(signal.getsignal(_TEST_SIGNAL), suspend_handler)
        finally:
            signal.signal(_TEST_SIGNAL, original)

    def test_register_int_handler(self):
        original = signal.getsignal(signal.SIGINT)
        try:
            register_int_handler(suspend_handler)
            self.assertIs(signal.getsignal(signal.SIGINT), suspend_handler)
        finally:
            signal.signal(signal.SIGINT, original)

    def test_register_term_handler(self):
        original = signal.getsignal(signal.SIGTERM)
        try:
            register_term_handler(suspend_handler)
            self.assertIs(signal.getsignal(signal.SIGTERM), suspend_handler)
        finally:
            signal.signal(signal.SIGTERM, original)

    def test_register_handler_type_errors(self):
        with self.assertRaises(TypeError):
            register_handler("SIGINT", suspend_handler)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_handler(signal.SIGINT, "not callable")  # type: ignore[arg-type]

    def test_interrupt_handler(self):
        with self.assertRaises(KeyboardInterrupt):
            interrupt_handler(signal.SIGINT, None)

    def test_suspend_handler(self):
        self.assertIsNone(suspend_handler(signal.SIGINT, None))

    def test_alarm(self):
        self.assertEqual(alarm(0), 0)

    def test_alarm_type_errors(self):
        with self.assertRaises(TypeError):
            alarm("5")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            alarm(-1)

    def test_pause_is_callable(self):
        self.assertTrue(callable(pause))

    def test_signal_info(self):
        info = signal_info()
        self.assertIsInstance(info, dict)
        self.assertIn("names", info)
        self.assertIn("sigint_handler", info)
        self.assertIn("alarm_available", info)

    def test_unregister_handler(self):
        original = signal.getsignal(_TEST_SIGNAL)
        try:
            unregister_handler(_TEST_SIGNAL)
            self.assertIs(signal.getsignal(_TEST_SIGNAL), signal.SIG_DFL)
        finally:
            signal.signal(_TEST_SIGNAL, original)

    def test_is_valid_signal_rejects_bool(self):
        # bool is an int subclass, but it is not a signal number.
        self.assertFalse(is_valid_signal(True))
        self.assertFalse(is_valid_signal(False))

    def test_get_signal_name_rejects_bool(self):
        with self.assertRaises(TypeError):
            get_signal_name(True)  # type: ignore[arg-type]

    def test_get_handler_rejects_bool(self):
        with self.assertRaises(TypeError):
            get_handler(True)  # type: ignore[arg-type]

    def test_set_handler_rejects_bool(self):
        sig = signal.SIGHUP if hasattr(signal, "SIGHUP") else signal.SIGINT
        original = signal.getsignal(sig)
        try:
            with self.assertRaises(TypeError):
                set_handler(True, suspend_handler)  # type: ignore[arg-type]
        finally:
            signal.signal(sig, original)

    def test_register_handler_rejects_bool(self):
        sig = signal.SIGHUP if hasattr(signal, "SIGHUP") else signal.SIGINT
        original = signal.getsignal(sig)
        try:
            with self.assertRaises(TypeError):
                register_handler(True, suspend_handler)  # type: ignore[arg-type]
        finally:
            signal.signal(sig, original)

    def test_unregister_handler_rejects_bool(self):
        sig = signal.SIGHUP if hasattr(signal, "SIGHUP") else signal.SIGINT
        original = signal.getsignal(sig)
        try:
            with self.assertRaises(TypeError):
                unregister_handler(True)  # type: ignore[arg-type]
        finally:
            signal.signal(sig, original)

    def test_alarm_rejects_bool(self):
        previous = signal.alarm(0)
        try:
            with self.assertRaises(TypeError):
                alarm(True)  # type: ignore[arg-type]
        finally:
            signal.alarm(previous)

    def test_signal_strsignal(self):
        # The wrapper delegates to signal.strsignal for every valid signal.
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            if hasattr(signal, "SIGINT") and is_valid_signal(sig):
                self.assertEqual(signal_strsignal(sig), signal.strsignal(sig))
        self.assertIsInstance(signal_strsignal(signal.SIGINT), (str, type(None)))

    def test_signal_strsignal_type_errors(self):
        with self.assertRaises(TypeError):
            signal_strsignal("SIGINT")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            signal_strsignal(None)  # type: ignore[arg-type]

    def test_signal_strsignal_value_error(self):
        with self.assertRaises(ValueError):
            signal_strsignal(999999)

    def test_signal_strsignal_rejects_bool(self):
        with self.assertRaises(TypeError):
            signal_strsignal(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            signal_strsignal(False)  # type: ignore[arg-type]


class TestSetitimer(unittest.TestCase):
    def test_setitimer_delegates(self):
        with mock.patch.object(signal, "setitimer", return_value=(0.0, 0.0)) as m:
            result = setitimer(signal.ITIMER_REAL, 0.5, 0.25)
        self.assertEqual(result, (0.0, 0.0))
        m.assert_called_once_with(signal.ITIMER_REAL, 0.5, 0.25)

    def test_setitimer_defaults_interval(self):
        with mock.patch.object(signal, "setitimer", return_value=(1.0, 0.0)) as m:
            setitimer(signal.ITIMER_REAL, 1)
        m.assert_called_once_with(signal.ITIMER_REAL, 1.0, 0.0)

    def test_setitimer_invalid_which(self):
        with self.assertRaises(ValueError):
            setitimer(999999, 1)
        with self.assertRaises(TypeError):
            setitimer(True, 1)  # type: ignore[arg-type]

    def test_setitimer_invalid_times(self):
        with self.assertRaises(TypeError):
            setitimer(signal.ITIMER_REAL, "1")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            setitimer(signal.ITIMER_REAL, -1)
        with self.assertRaises(ValueError):
            setitimer(signal.ITIMER_REAL, 1, float("inf"))

    def test_setitimer_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                setitimer(signal.ITIMER_REAL, 1)


class TestGetitimer(unittest.TestCase):
    def test_getitimer_delegates(self):
        with mock.patch.object(signal, "getitimer", return_value=(0.0, 0.0)) as m:
            self.assertEqual(getitimer(signal.ITIMER_VIRTUAL), (0.0, 0.0))
        m.assert_called_once_with(signal.ITIMER_VIRTUAL)

    def test_getitimer_invalid_which(self):
        with self.assertRaises(ValueError):
            getitimer(999999)
        with self.assertRaises(TypeError):
            getitimer(False)  # type: ignore[arg-type]

    def test_getitimer_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                getitimer(signal.ITIMER_REAL)


class TestSiginterrupt(unittest.TestCase):
    def test_siginterrupt_delegates(self):
        with mock.patch.object(signal, "siginterrupt") as m:
            siginterrupt(signal.SIGINT, False)
        m.assert_called_once_with(signal.SIGINT, False)

    def test_siginterrupt_defaults_flag(self):
        with mock.patch.object(signal, "siginterrupt") as m:
            siginterrupt(signal.SIGTERM)
        m.assert_called_once_with(signal.SIGTERM, True)

    def test_siginterrupt_invalid(self):
        with self.assertRaises(TypeError):
            siginterrupt("SIGINT")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            siginterrupt(999999)
        with self.assertRaises(TypeError):
            siginterrupt(signal.SIGINT, 1)  # type: ignore[arg-type]


class TestSigpending(unittest.TestCase):
    def test_sigpending_returns_set(self):
        result = sigpending()
        self.assertIsInstance(result, set)

    def test_sigpending_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                sigpending()


class TestWaitFunctions(unittest.TestCase):
    def test_sigwaitinfo_delegates(self):
        sentinel = object()
        with mock.patch.object(signal, "sigwaitinfo", return_value=sentinel) as m:
            result = sigwaitinfo([signal.SIGUSR1, signal.SIGUSR2])
        self.assertIs(result, sentinel)
        m.assert_called_once_with({signal.SIGUSR1, signal.SIGUSR2})

    def test_sigwaitinfo_single(self):
        with mock.patch.object(signal, "sigwaitinfo", return_value=None) as m:
            sigwaitinfo((signal.SIGINT,))
        m.assert_called_once_with({signal.SIGINT})

    def test_sigwaitinfo_invalid(self):
        with self.assertRaises(ValueError):
            sigwaitinfo([])
        with self.assertRaises(ValueError):
            sigwaitinfo([999999])
        with self.assertRaises(TypeError):
            sigwaitinfo("SIGINT")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sigwaitinfo([signal.SIGINT, True])  # type: ignore[list-item]

    def test_sigwaitinfo_bad_sigset(self):
        with self.assertRaises(TypeError):
            sigwaitinfo("SIGINT")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sigwaitinfo([signal.SIGINT, True])  # type: ignore[list-item]

    def test_sigtimedwait_delegates(self):
        sentinel = object()
        with mock.patch.object(signal, "sigtimedwait", return_value=sentinel) as m:
            self.assertIs(sigtimedwait([signal.SIGTERM], 0.0), sentinel)
        m.assert_called_once_with({signal.SIGTERM}, 0.0)

    def test_sigtimedwait_invalid(self):
        with self.assertRaises(ValueError):
            sigtimedwait([signal.SIGINT], -0.5)
        with self.assertRaises(ValueError):
            sigtimedwait([signal.SIGINT], float("nan"))

    def test_sigwait_delegates(self):
        with mock.patch.object(signal, "sigwait", return_value=signal.SIGUSR1) as m:
            self.assertEqual(sigwait({signal.SIGUSR1}), signal.SIGUSR1)
        m.assert_called_once_with({signal.SIGUSR1})

    def test_sigwait_empty_invalid(self):
        with self.assertRaises(ValueError):
            sigwait([])

    def test_sigwaitinfo_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                sigwaitinfo([signal.SIGINT])

    def test_sigtimedwait_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                sigtimedwait([signal.SIGINT], 0.0)

    def test_sigwait_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                sigwait([signal.SIGINT])

    def test_pthread_sigmask_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                pthread_sigmask(signal.SIG_BLOCK, [signal.SIGINT])

    def test_pthread_kill_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                pthread_kill(os.getpid(), signal.SIGINT)

    def test_raise_signal_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                raise_signal(signal.SIGINT)

    def test_set_wakeup_fd_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(AttributeError):
                set_wakeup_fd(0)

    def test_pidfd_send_signal_unavailable(self):
        with mock.patch.object(signal_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                pidfd_send_signal(7, signal.SIGINT)


class TestPthreadSigmask(unittest.TestCase):
    def test_pthread_sigmask_delegates(self):
        with mock.patch.object(
            signal, "pthread_sigmask", return_value={signal.SIGINT}
        ) as m:
            old = pthread_sigmask(signal.SIG_BLOCK, [signal.SIGUSR1])
        self.assertEqual(old, {signal.SIGINT})
        m.assert_called_once_with(signal.SIG_BLOCK, {signal.SIGUSR1})

    def test_pthread_sigmask_empty_mask(self):
        with mock.patch.object(signal, "pthread_sigmask", return_value=set()) as m:
            pthread_sigmask(signal.SIG_SETMASK, [])
        m.assert_called_once_with(signal.SIG_SETMASK, set())

    def test_pthread_sigmask_invalid_how(self):
        with self.assertRaises(ValueError):
            pthread_sigmask(999, [signal.SIGINT])
        with self.assertRaises(TypeError):
            pthread_sigmask(False, [])  # type: ignore[arg-type]

    def test_pthread_sigmask_invalid_mask(self):
        with self.assertRaises(ValueError):
            pthread_sigmask(signal.SIG_BLOCK, [999999])
        with self.assertRaises(TypeError):
            pthread_sigmask(signal.SIG_BLOCK, "SIGINT")  # type: ignore[arg-type]


class TestPthreadKill(unittest.TestCase):
    def test_pthread_kill_delegates(self):
        with mock.patch.object(signal, "pthread_kill") as m:
            self.assertIsNone(pthread_kill(os.getpid(), signal.SIGUSR1))
        m.assert_called_once_with(os.getpid(), signal.SIGUSR1)

    def test_pthread_kill_invalid(self):
        with self.assertRaises(ValueError):
            pthread_kill(0, signal.SIGINT)
        with self.assertRaises(TypeError):
            pthread_kill(os.getpid(), True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            pthread_kill(os.getpid(), 999999)


class TestRaiseSignal(unittest.TestCase):
    def test_raise_signal_delegates(self):
        with mock.patch.object(signal, "raise_signal") as m:
            self.assertIsNone(raise_signal(signal.SIGUSR1))
        m.assert_called_once_with(signal.SIGUSR1)

    def test_raise_signal_invalid(self):
        with self.assertRaises(TypeError):
            raise_signal(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            raise_signal(999999)


class TestSetWakeupFd(unittest.TestCase):
    def test_set_wakeup_fd_delegates(self):
        with mock.patch.object(signal, "set_wakeup_fd", return_value=-1) as m:
            self.assertEqual(set_wakeup_fd(0), -1)
        m.assert_called_once_with(0, warn_on_full_buffer=True)

    def test_set_wakeup_fd_no_warn(self):
        with mock.patch.object(signal, "set_wakeup_fd", return_value=0) as m:
            set_wakeup_fd(3, warn_on_full_buffer=False)
        m.assert_called_once_with(3, warn_on_full_buffer=False)

    def test_set_wakeup_fd_invalid(self):
        with self.assertRaises(TypeError):
            set_wakeup_fd(True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            set_wakeup_fd(-1)
        with self.assertRaises(TypeError):
            set_wakeup_fd(0, warn_on_full_buffer=1)  # type: ignore[arg-type]


class TestPidfdSendSignal(unittest.TestCase):
    def test_pidfd_send_signal_delegates(self):
        with mock.patch.object(signal, "pidfd_send_signal") as m:
            pidfd_send_signal(7, signal.SIGUSR1)
        m.assert_called_once_with(7, signal.SIGUSR1, None, 0)

    def test_pidfd_send_signal_with_siginfo(self):
        with mock.patch.object(signal, "pidfd_send_signal") as m:
            pidfd_send_signal(7, signal.SIGUSR1, b"payload", flags=1)
        m.assert_called_once_with(7, signal.SIGUSR1, b"payload", 1)

    def test_pidfd_send_signal_accepts_bytearray(self):
        with mock.patch.object(signal, "pidfd_send_signal") as m:
            pidfd_send_signal(7, signal.SIGUSR1, bytearray(b"x"))
        m.assert_called_once_with(7, signal.SIGUSR1, b"x", 0)

    def test_pidfd_send_signal_invalid(self):
        with self.assertRaises(ValueError):
            pidfd_send_signal(-1, signal.SIGINT)
        with self.assertRaises(TypeError):
            pidfd_send_signal(True, signal.SIGINT)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            pidfd_send_signal(7, signal.SIGINT, "not bytes")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            pidfd_send_signal(7, signal.SIGINT, None, -1)


class TestRealSignalPaths(unittest.TestCase):
    """Exercise the wrappers against the real platform where safe."""

    def test_setitimer_getitimer_round_trip(self):
        try:
            setitimer(signal.ITIMER_REAL, 0.0, 0.0)
        except (AttributeError, OSError):
            self.skipTest("setitimer unavailable")
        try:
            remaining, interval = getitimer(signal.ITIMER_REAL)
            self.assertIsInstance(remaining, float)
            self.assertIsInstance(interval, float)
            self.assertGreaterEqual(remaining, 0.0)
        finally:
            setitimer(signal.ITIMER_REAL, 0.0, 0.0)

    def test_pthread_sigmask_round_trip(self):
        if not hasattr(signal, "pthread_sigmask"):
            self.skipTest("pthread_sigmask unavailable")
        original = set(signal.pthread_sigmask(signal.SIG_BLOCK, []))
        try:
            previous = pthread_sigmask(signal.SIG_BLOCK, {signal.SIGUSR1})
            self.assertEqual(previous, original)
            self.assertEqual(
                pthread_sigmask(signal.SIG_UNBLOCK, {signal.SIGUSR1}),
                original | {signal.SIGUSR1},
            )
            self.assertEqual(
                pthread_sigmask(signal.SIG_SETMASK, set(original)),
                original,
            )
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, set(original))

    def test_raise_signal_delivers(self):
        received = []

        def handler(signum, frame):
            received.append(signum)

        original = signal.getsignal(signal.SIGUSR1)
        signal.signal(signal.SIGUSR1, handler)
        try:
            raise_signal(signal.SIGUSR1)
            self.assertEqual(received, [signal.SIGUSR1])
        finally:
            signal.signal(signal.SIGUSR1, original)

    def test_sigpending_reflects_blocked_signal(self):
        if not hasattr(signal, "sigpending"):
            self.skipTest("sigpending unavailable")
        # Install a no-op handler so a pending SIGUSR1 is never delivered to
        # the default (terminating) action while the mask is being restored.
        original = signal.signal(signal.SIGUSR1, lambda s, f: None)
        old = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGUSR1})
        try:
            os.kill(os.getpid(), signal.SIGUSR1)
            self.assertIn(signal.SIGUSR1, sigpending())
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, set(old))
            signal.signal(signal.SIGUSR1, original)


if __name__ == "__main__":
    unittest.main()
