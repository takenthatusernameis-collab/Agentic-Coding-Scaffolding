"""Tests for asyncio_subprocess_utils."""

import asyncio

import pytest

from asyncio_subprocess_utils import (
    DEVNULL,
    PIPE,
    STDOUT,
    Process,
    create_subprocess_exec,
    create_subprocess_shell,
    read_subprocess_output,
    run_shell,
    run_subprocess,
)


def test_reexport_identity():
    import asyncio_subprocess_utils as mod

    assert mod.DEVNULL is DEVNULL
    assert mod.PIPE is PIPE
    assert mod.Process is Process
    assert mod.STDOUT is STDOUT


def test_run_subprocess_returns_exit_code_output():
    code, out, err = run_subprocess(["true"])
    assert code == 0
    assert out == ""
    assert err == ""


def test_run_subprocess_captures_output():
    code, out, err = run_subprocess(["echo", "hello"])
    assert code == 0
    assert out.strip() == "hello"
    assert err == ""


def test_run_subprocess_rejects_bare_string():
    with pytest.raises(TypeError):
        run_subprocess("true")  # type: ignore[arg-type]


def test_run_subprocess_rejects_non_string_args():
    with pytest.raises(TypeError):
        run_subprocess([1, 2, 3])  # type: ignore[arg-type]


def test_run_subprocess_rejects_empty_command():
    with pytest.raises(ValueError):
        run_subprocess([])


def test_run_subprocess_rejects_bad_timeout():
    with pytest.raises(TypeError):
        run_subprocess(["true"], timeout="slow")  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        run_subprocess(["true"], timeout=-1)


def test_run_shell_returns_exit_code_output():
    code, out, err = run_shell("true")
    assert code == 0
    assert out == ""
    assert err == ""


def test_run_shell_rejects_empty_command():
    with pytest.raises(ValueError):
        run_shell("")


def test_read_subprocess_output_returns_stdout():
    assert read_subprocess_output(["echo", "hello"]).strip() == "hello"
    assert read_subprocess_output(["true"]) == ""


def test_create_subprocess_exec_returns_process():

    async def _go() -> Process:
        proc = await create_subprocess_exec("true")
        await proc.wait()
        return proc

    proc = asyncio.run(_go())
    assert isinstance(proc, Process)
    assert proc.returncode == 0


def test_create_subprocess_exec_validates_args():
    with pytest.raises(TypeError):
        asyncio.run(create_subprocess_exec(1, 2))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        asyncio.run(create_subprocess_exec())


def test_create_subprocess_shell_returns_process():

    async def _go() -> Process:
        proc = await create_subprocess_shell("true")
        await proc.wait()
        return proc

    proc = asyncio.run(_go())
    assert isinstance(proc, Process)
    assert proc.returncode == 0


def test_create_subprocess_shell_validates_command():
    with pytest.raises(TypeError):
        asyncio.run(create_subprocess_shell(123))  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        asyncio.run(create_subprocess_shell(""))
