import tracemalloc

import pytest

import tracemalloc_utils


def test_is_tracing():
    tracemalloc.stop()
    assert tracemalloc_utils.is_tracing() is False


def test_start_stop():
    tracemalloc_utils.start(1)
    assert tracemalloc_utils.is_tracing() is True
    tracemalloc_utils.stop()
    assert tracemalloc_utils.is_tracing() is False


def test_get_traced_memory():
    tracemalloc_utils.start(1)
    current, peak = tracemalloc_utils.get_traced_memory()
    assert isinstance(current, int)
    assert isinstance(peak, int)
    tracemalloc_utils.stop()


def test_traceback_limit():
    assert isinstance(tracemalloc_utils.get_traceback_limit(), int)


def test_clear_traces():
    tracemalloc_utils.start(1)
    tracemalloc_utils.clear_traces()
    tracemalloc_utils.stop()


def test_start_rejects_bool_nframes():
    tracemalloc.stop()
    with pytest.raises(TypeError):
        tracemalloc_utils.start(True)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        tracemalloc_utils.start(False)  # type: ignore[arg-type]


def test_start_rejects_non_int_nframes():
    tracemalloc.stop()
    with pytest.raises(TypeError):
        tracemalloc_utils.start(1.5)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        tracemalloc_utils.start("3")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        tracemalloc_utils.start(None)  # type: ignore[arg-type]


def test_start_rejects_out_of_range_nframes():
    tracemalloc.stop()
    with pytest.raises(ValueError):
        tracemalloc_utils.start(0)
    with pytest.raises(ValueError):
        tracemalloc_utils.start(-1)
    with pytest.raises(ValueError):
        tracemalloc_utils.start(65536)
    with pytest.raises(ValueError):
        tracemalloc_utils.start(100000)


def test_start_accepts_valid_bounds():
    tracemalloc.stop()
    tracemalloc_utils.start(1)
    tracemalloc_utils.stop()
    tracemalloc.stop()
    tracemalloc_utils.start(65535)
    tracemalloc_utils.stop()
