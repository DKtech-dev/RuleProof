"""Wall-clock guard for synchronous entry points."""
from contextlib import contextmanager
import signal
from threading import current_thread, main_thread
from time import monotonic


class WallTimeout(TimeoutError):
    pass


def _alarm(*_):
    raise WallTimeout("wall-clock timeout")


@contextmanager
def wall_limit(seconds):
    deadline = monotonic() + seconds
    # Leave an existing process timer under its owner's control.
    can_interrupt = (hasattr(signal, "setitimer") and current_thread() is main_thread()
                     and signal.getitimer(signal.ITIMER_REAL)[0] == 0)
    previous = signal.signal(signal.SIGALRM, _alarm) if can_interrupt else None
    try:
        if can_interrupt:
            signal.setitimer(signal.ITIMER_REAL, seconds)
        yield deadline
        if monotonic() >= deadline:
            raise WallTimeout("wall-clock timeout")
    finally:
        if can_interrupt:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)
