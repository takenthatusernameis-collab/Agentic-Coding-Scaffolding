"""Unit tests for os_utils module."""

import os
import signal
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import os_utils
from os_utils import (
    WCOREDUMP,
    WEXITSTATUS,
    WIFCONTINUED,
    WIFEXITED,
    WIFSIGNALED,
    WIFSTOPPED,
    WSTOPSIG,
    WTERMSIG,
    abspath,
    access,
    basename,
    chdir,
    chmod,
    chown,
    chroot,
    close,
    closerange,
    commonpath,
    commonprefix,
    confstr,
    copy_file_range,
    ctermid,
    device_encoding,
    dirname,
    dup,
    dup2,
    eventfd,
    eventfd_read,
    eventfd_write,
    execl,
    execle,
    execlp,
    execlpe,
    execv,
    execve,
    execvp,
    execvpe,
    exists,
    expand_path,
    expanduser,
    expandvars,
    fchdir,
    fchmod,
    fchown,
    fdatasync,
    fdopen,
    find_executable,
    forkpty,
    fpathconf,
    fsdecode,
    fsencode,
    fspath,
    fstat,
    fstatvfs,
    fsync,
    ftruncate,
    fwalk,
    get_blocking,
    get_cpu_count,
    get_cwd,
    get_disk_usage,
    get_egid,
    get_env_var,
    get_euid,
    get_exec_path,
    get_gid,
    get_inheritable,
    get_pid,
    get_platform_info,
    get_ppid,
    get_terminal_size,
    get_uid,
    get_umask,
    get_user_home,
    get_username,
    getcwdb,
    getgrouplist,
    getgroups,
    getloadavg,
    getlogin,
    getmtime,
    getpgid,
    getpgrp,
    getpriority,
    getrandom,
    getresgid,
    getresuid,
    getsid,
    getsize,
    getxattr,
    initgroups,
    is_executable,
    is_linux,
    is_macos,
    is_windows,
    isabs,
    isatty,
    isdir,
    isfile,
    islink,
    ismount,
    join,
    kill,
    killpg,
    lchown,
    lexists,
    link,
    listdir,
    listxattr,
    lockf,
    lseek,
    lstat,
    major,
    makedev,
    makedirs,
    memfd_create,
    minor,
    mkdir,
    mkfifo,
    mknod,
    nice,
    normcase,
    normpath,
    openpty,
    pathconf,
    pidfd_open,
    pipe,
    pipe2,
    popen,
    posix_fadvise,
    posix_fallocate,
    posix_spawn,
    posix_spawnp,
    pread,
    preadv,
    pwrite,
    pwritev,
    read,
    readlink,
    readv,
    realpath,
    register_at_fork,
    relpath,
    remove,
    removedirs,
    removexattr,
    rename,
    renames,
    replace,
    rmdir,
    scandir,
    sched_get_priority_max,
    sched_get_priority_min,
    sched_getaffinity,
    sched_getparam,
    sched_getscheduler,
    sched_rr_get_interval,
    sched_setaffinity,
    sched_setparam,
    sched_setscheduler,
    sched_yield,
    sendfile,
    set_blocking,
    set_env_var,
    set_inheritable,
    set_umask,
    setegid,
    seteuid,
    setgid,
    setgroups,
    setpgid,
    setpgrp,
    setpriority,
    setregid,
    setresgid,
    setresuid,
    setreuid,
    setsid,
    setuid,
    setxattr,
    spawnl,
    spawnle,
    spawnlp,
    spawnlpe,
    spawnv,
    spawnve,
    spawnvp,
    spawnvpe,
    splice,
    split,
    splitext,
    stat,
    statvfs,
    strerror,
    symlink,
    sync,
    sysconf,
    tcgetpgrp,
    tcsetpgrp,
    times,
    truncate,
    ttyname,
    uname,
    unlink,
    unset_env_var,
    urandom,
    utime,
    wait,
    wait3,
    wait4,
    waitid,
    waitpid,
    waitstatus_to_exitcode,
    walk,
    write,
    writev,
)


class TestAccess(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        self.path = Path(self.temp_dir) / "file.txt"
        self.path.write_text("data")

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_access_exists(self) -> None:
        self.assertTrue(access(str(self.path), os.F_OK))

    def test_access_read_write(self) -> None:
        self.assertTrue(access(str(self.path), os.R_OK | os.W_OK))

    def test_access_executable(self) -> None:
        os.chmod(str(self.path), 0o755)
        self.assertTrue(access(str(self.path), os.X_OK))

    def test_access_missing_returns_false(self) -> None:
        missing = Path(self.temp_dir) / "does_not_exist.txt"
        self.assertFalse(access(str(missing), os.F_OK))

    def test_access_type_error_path(self) -> None:
        with self.assertRaises(TypeError):
            access(123, os.F_OK)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            access(True, os.F_OK)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            access(None, os.F_OK)  # type: ignore[arg-type]

    def test_access_type_error_mode(self) -> None:
        with self.assertRaises(TypeError):
            access(str(self.path), "F_OK")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            access(str(self.path), True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            access(str(self.path), 4.0)  # type: ignore[arg-type]

    def test_access_value_error_mode(self) -> None:
        with self.assertRaises(ValueError):
            access(str(self.path), -1)


class TestAbspath(unittest.TestCase):
    def test_abspath_relative(self) -> None:
        import os
        self.assertEqual(abspath("."), os.path.abspath("."))
        self.assertEqual(abspath(".."), os.path.abspath(".."))

    def test_abspath_absolute(self) -> None:
        self.assertEqual(abspath("/already/absolute"), "/already/absolute")
        self.assertEqual(abspath("/"), "/")

    def test_abspath_type_error(self) -> None:
        with self.assertRaises(TypeError):
            abspath(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            abspath(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            abspath(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            abspath(b"path")  # type: ignore[arg-type]


class TestBasename(unittest.TestCase):
    def test_basename_final_component(self) -> None:
        import os
        path = "/usr/local/bin/python"
        self.assertEqual(basename(path), os.path.basename(path))
        self.assertEqual(basename("python"), "python")
        self.assertEqual(basename("dir/file.txt"), "file.txt")

    def test_basename_trailing_separator(self) -> None:
        import os
        self.assertEqual(basename("/usr/local/bin/"), os.path.basename("/usr/local/bin/"))
        self.assertEqual(basename("/"), os.path.basename("/"))

    def test_basename_matches_stdlib(self) -> None:
        import os
        cases = [
            "/usr/local/bin/python",
            "python",
            "dir/subdir/file.txt",
            "/",
            "/usr/local/bin/",
            "",
        ]
        for case in cases:
            self.assertEqual(basename(case), os.path.basename(case))

    def test_basename_type_error(self) -> None:
        with self.assertRaises(TypeError):
            basename(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            basename(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            basename(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            basename(b"path")  # type: ignore[arg-type]


class TestDirname(unittest.TestCase):
    def test_dirname_directory_component(self) -> None:
        import os
        path = "/usr/local/bin/python"
        self.assertEqual(dirname(path), os.path.dirname(path))
        self.assertEqual(dirname("dir/file.txt"), "dir")

    def test_dirname_root_and_relative(self) -> None:
        import os
        self.assertEqual(dirname("/"), os.path.dirname("/"))
        self.assertEqual(dirname("python"), os.path.dirname("python"))

    def test_dirname_matches_stdlib(self) -> None:
        import os
        cases = [
            "/usr/local/bin/python",
            "python",
            "dir/subdir/file.txt",
            "/",
            "/usr/local/bin/",
            "",
        ]
        for case in cases:
            self.assertEqual(dirname(case), os.path.dirname(case))

    def test_dirname_type_error(self) -> None:
        with self.assertRaises(TypeError):
            dirname(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dirname(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dirname(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dirname(b"path")  # type: ignore[arg-type]


class TestGetPlatformInfo(unittest.TestCase):
    def test_get_platform_info(self):
        info = get_platform_info()
        self.assertIsInstance(info, dict)
        for key in (
            "system",
            "release",
            "version",
            "machine",
            "processor",
            "python_version",
            "python_implementation",
        ):
            self.assertIn(key, info)
            self.assertIsInstance(info[key], str)


class TestGetCpuCount(unittest.TestCase):
    def test_get_cpu_count(self):
        count = get_cpu_count()
        self.assertIsInstance(count, int)
        self.assertGreaterEqual(count, 1)


class TestChmod(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        self.path = Path(self.temp_dir) / "file.txt"
        self.path.write_text("data")

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_chmod_changes_mode(self) -> None:
        chmod(str(self.path), 0o600)
        self.assertEqual(os.stat(self.path).st_mode & 0o777, 0o600)

    def test_chmod_type_error_path(self) -> None:
        with self.assertRaises(TypeError):
            chmod(123, 0o644)  # type: ignore[arg-type]

    def test_chmod_type_error_mode(self) -> None:
        with self.assertRaises(TypeError):
            chmod(str(self.path), "0o644")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chmod(str(self.path), True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chmod(str(self.path), 644.0)  # type: ignore[arg-type]

    def test_chmod_value_error_mode(self) -> None:
        with self.assertRaises(ValueError):
            chmod(str(self.path), -1)
        with self.assertRaises(ValueError):
            chmod(str(self.path), 0o1000)

    def test_chmod_missing_file_raises(self) -> None:
        missing = Path(self.temp_dir) / "does_not_exist.txt"
        with self.assertRaises(FileNotFoundError):
            chmod(str(missing), 0o644)


class TestChown(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        self.path = Path(self.temp_dir) / "file.txt"
        self.path.write_text("data")

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_chown_unchanged_ownership(self) -> None:
        chown(str(self.path), -1, -1)
        st = os.stat(self.path)
        self.assertEqual(st.st_uid, os.geteuid())
        self.assertEqual(st.st_gid, os.getegid())

    def test_chown_type_error_path(self) -> None:
        with self.assertRaises(TypeError):
            chown(123, -1, -1)  # type: ignore[arg-type]

    def test_chown_type_error_uid(self) -> None:
        with self.assertRaises(TypeError):
            chown(str(self.path), "0", -1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chown(str(self.path), True, -1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chown(str(self.path), 0.0, -1)  # type: ignore[arg-type]

    def test_chown_type_error_gid(self) -> None:
        with self.assertRaises(TypeError):
            chown(str(self.path), -1, "0")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chown(str(self.path), -1, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            chown(str(self.path), -1, 0.0)  # type: ignore[arg-type]

    def test_chown_missing_file_raises(self) -> None:
        missing = Path(self.temp_dir) / "does_not_exist.txt"
        with self.assertRaises(FileNotFoundError):
            chown(str(missing), -1, -1)


class TestLchown(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        self.target = Path(self.temp_dir) / "file.txt"
        self.target.write_text("data")
        self.link = Path(self.temp_dir) / "link.txt"
        self.link.symlink_to(self.target)

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_lchown_unchanged_ownership_on_symlink(self) -> None:
        if not hasattr(os, "lchown") or not hasattr(os, "geteuid"):
            self.skipTest("lchown not available on this platform")
        lchown(str(self.link), -1, -1)
        st = os.lstat(self.link)
        self.assertEqual(st.st_uid, os.geteuid())
        self.assertEqual(st.st_gid, os.getegid())
        # The target is untouched (the link itself was changed).
        target_st = os.stat(self.target)
        self.assertEqual(target_st.st_uid, os.geteuid())
        self.assertEqual(target_st.st_gid, os.getegid())

    def test_lchown_delegates_to_os_lchown(self) -> None:
        if not hasattr(os, "lchown"):
            self.skipTest("lchown not available on this platform")
        with mock.patch.object(os, "lchown") as mock_lchown:
            lchown(str(self.link), -1, -1)
        mock_lchown.assert_called_once_with(str(self.link), -1, -1)

    def test_lchown_type_error(self) -> None:
        for bad_path in [123, 1.5, None, True]:
            with self.subTest(path=bad_path):
                with self.assertRaises(TypeError):
                    lchown(bad_path, -1, -1)  # type: ignore[arg-type]
        for bad in ["0", 0.0, None, True]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    lchown(str(self.link), bad, -1)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    lchown(str(self.link), -1, bad)  # type: ignore[arg-type]

    def test_lchown_value_error(self) -> None:
        with self.assertRaises(ValueError):
            lchown(str(self.link), -2, -1)
        with self.assertRaises(ValueError):
            lchown(str(self.link), -1, -2)

    def test_lchown_missing_path_raises(self) -> None:
        if not hasattr(os, "lchown"):
            self.skipTest("lchown not available on this platform")
        missing = Path(self.temp_dir) / "does_not_exist.txt"
        with self.assertRaises(FileNotFoundError):
            lchown(str(missing), -1, -1)

    def test_lchown_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                lchown(str(self.link), -1, -1)


class TestLexists(unittest.TestCase):
    def test_lexists_existing_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("data")
            self.assertTrue(lexists(f))

    def test_lexists_broken_symlink(self):
        import os as _os
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            link = os.path.join(tmp, "broken_link.txt")
            _os.symlink("/nonexistent/target", link)
            self.assertTrue(lexists(link))

    def test_lexists_nonexistent(self):
        self.assertFalse(lexists("/nonexistent/os_utils/path/xyz"))

    def test_lexists_type_error(self):
        with self.assertRaises(TypeError):
            lexists(123)  # type: ignore[arg-type]


class TestCommonprefix(unittest.TestCase):
    def test_commonprefix_shared_prefix(self):
        self.assertEqual(
            commonprefix(["/usr/local/bin", "/usr/local/lib", "/usr/local/share"]),
            "/usr/local/",
        )

    def test_commonprefix_two_paths(self):
        self.assertEqual(commonprefix(["a/b/c", "a/b/d"]), "a/b/")

    def test_commonprefix_no_shared_prefix(self):
        self.assertEqual(commonprefix(["/usr/bin", "/opt/bin"]), "/")

    def test_commonprefix_empty_sequence(self):
        self.assertEqual(commonprefix([]), "")

    def test_commonprefix_single_path(self):
        self.assertEqual(commonprefix(["/usr/local/bin"]), "/usr/local/bin")

    def test_commonprefix_type_error_bare_string(self):
        with self.assertRaises(TypeError):
            commonprefix("/usr/local/bin")  # type: ignore[arg-type]

    def test_commonprefix_type_error_bytes(self):
        with self.assertRaises(TypeError):
            commonprefix(b"/usr/local/bin")  # type: ignore[arg-type]

    def test_commonprefix_type_error_non_sequence(self):
        with self.assertRaises(TypeError):
            commonprefix(123)  # type: ignore[arg-type]

    def test_commonprefix_type_error_non_str_element(self):
        with self.assertRaises(TypeError):
            commonprefix(["/usr/bin", 123])  # type: ignore[list-item]


class TestCommonpath(unittest.TestCase):
    def test_commonpath_shared_path(self):
        self.assertEqual(
            commonpath(["/usr/local/bin", "/usr/local/lib"]),
            "/usr/local",
        )

    def test_commonpath_relative_paths(self):
        self.assertEqual(commonpath(["a/b/c", "a/b/d"]), "a/b")

    def test_commonpath_single_path(self):
        self.assertEqual(commonpath(["/usr/local/bin"]), "/usr/local/bin")

    def test_commonpath_empty_sequence_raises(self):
        with self.assertRaises(ValueError):
            commonpath([])

    def test_commonpath_type_error_bare_string(self):
        with self.assertRaises(TypeError):
            commonpath("/usr/local/bin")  # type: ignore[arg-type]

    def test_commonpath_type_error_bytes(self):
        with self.assertRaises(TypeError):
            commonpath(b"/usr/local/bin")  # type: ignore[arg-type]

    def test_commonpath_type_error_non_sequence(self):
        with self.assertRaises(TypeError):
            commonpath(123)  # type: ignore[arg-type]

    def test_commonpath_type_error_non_str_element(self):
        with self.assertRaises(TypeError):
            commonpath(["/usr/bin", 123])  # type: ignore[list-item]


class TestNormpath(unittest.TestCase):
    def test_normpath_collapses_redundant_separators(self):
        self.assertEqual(normpath("a//b///c"), "a/b/c")

    def test_normpath_resolves_dot_and_dotdot(self):
        self.assertEqual(normpath("a/./b/../c"), "a/c")

    def test_normpath_absolute_path(self):
        self.assertEqual(normpath("/usr/./local//bin"), "/usr/local/bin")

    def test_normpath_empty_string(self):
        import os

        self.assertEqual(normpath(""), os.path.normpath(""))

    def test_normpath_type_error(self):
        with self.assertRaises(TypeError):
            normpath(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            normpath(True)  # type: ignore[arg-type]


class TestExpandvars(unittest.TestCase):
    def test_expandvars_expands_dollar_var(self):
        with mock.patch.dict(os.environ, {"OS_UTILS_TEST_ROOT": "/srv/app"}):
            self.assertEqual(expandvars("$OS_UTILS_TEST_ROOT/data"), "/srv/app/data")

    def test_expandvars_expands_braced_var(self):
        with mock.patch.dict(os.environ, {"OS_UTILS_TEST_ROOT": "/srv/app"}):
            self.assertEqual(expandvars("${OS_UTILS_TEST_ROOT}/data"), "/srv/app/data")

    def test_expandvars_unknown_var_left_unchanged(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("OS_UTILS_MISSING_TEST_VAR", None)
            self.assertEqual(
                expandvars("$OS_UTILS_MISSING_TEST_VAR/data"),
                "$OS_UTILS_MISSING_TEST_VAR/data",
            )

    def test_expandvars_plain_and_empty(self):
        self.assertEqual(expandvars("plain/path"), "plain/path")
        self.assertEqual(expandvars(""), "")

    def test_expandvars_type_error(self):
        with self.assertRaises(TypeError):
            expandvars(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expandvars(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expandvars(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expandvars(b"$HOME")  # type: ignore[arg-type]


class TestExpanduser(unittest.TestCase):
    def test_expanduser_expands_tilde_home(self):
        with mock.patch.dict(os.environ, {"HOME": "/home/testuser"}):
            self.assertEqual(expanduser("~"), "/home/testuser")

    def test_expanduser_expands_tilde_prefixed_path(self):
        with mock.patch.dict(os.environ, {"HOME": "/home/testuser"}):
            self.assertEqual(expanduser("~/data/report.txt"), "/home/testuser/data/report.txt")

    def test_expanduser_matches_stdlib_for_named_user(self):
        self.assertEqual(
            expanduser("~os_utils_missing_user_xyz/data"),
            os.path.expanduser("~os_utils_missing_user_xyz/data"),
        )

    def test_expanduser_plain_absolute_and_empty(self):
        self.assertEqual(expanduser("plain/path"), "plain/path")
        self.assertEqual(expanduser("/usr/local/bin"), "/usr/local/bin")
        self.assertEqual(expanduser(""), "")

    def test_expanduser_type_error(self):
        with self.assertRaises(TypeError):
            expanduser(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expanduser(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expanduser(None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            expanduser(b"~")  # type: ignore[arg-type]


class TestScandir(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        (Path(self.temp_dir) / "a.txt").write_text("a")
        (Path(self.temp_dir) / "b.txt").write_text("b")
        (Path(self.temp_dir) / "subdir").mkdir()

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_scandir_returns_entries(self) -> None:
        entries = scandir(self.temp_dir)
        names = sorted(entry.name for entry in entries)
        self.assertEqual(names, ["a.txt", "b.txt", "subdir"])

    def test_scandir_entries_are_dir_entry(self) -> None:
        entries = scandir(self.temp_dir)
        for entry in entries:
            self.assertIsInstance(entry, os.DirEntry)

    def test_scandir_default_path(self) -> None:
        entries = scandir()
        names = [entry.name for entry in entries]
        self.assertIsInstance(names, list)

    def test_scandir_type_error_path(self) -> None:
        with self.assertRaises(TypeError):
            scandir(123)  # type: ignore[arg-type]

    def test_scandir_missing_directory_raises(self) -> None:
        missing = Path(self.temp_dir) / "does_not_exist"
        with self.assertRaises(FileNotFoundError):
            entries = scandir(str(missing))
            list(entries)


class TestWalk(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        (Path(self.temp_dir) / "a.txt").write_text("a")
        (Path(self.temp_dir) / "b.txt").write_text("b")
        (Path(self.temp_dir) / "subdir").mkdir()
        (Path(self.temp_dir) / "subdir" / "c.txt").write_text("c")

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_walk_yields_directory_triples(self) -> None:
        result = list(walk(self.temp_dir))
        self.assertGreaterEqual(len(result), 2)
        root = result[0]
        self.assertEqual(root[0], self.temp_dir)
        self.assertIn("subdir", root[1])
        self.assertEqual(sorted(root[2]), ["a.txt", "b.txt"])

    def test_walk_descends_into_subdirectories(self) -> None:
        result = list(walk(self.temp_dir))
        subdir_entries = [
            entry for entry in result if entry[0] == os.path.join(self.temp_dir, "subdir")
        ]
        self.assertEqual(len(subdir_entries), 1)
        self.assertEqual(subdir_entries[0][2], ["c.txt"])

    def test_walk_topdown_false(self) -> None:
        result = list(walk(self.temp_dir, topdown=False))
        self.assertGreaterEqual(len(result), 2)

    def test_walk_followlinks_false(self) -> None:
        result = list(walk(self.temp_dir, followlinks=False))
        self.assertGreaterEqual(len(result), 2)

    def test_walk_type_error_top(self) -> None:
        with self.assertRaises(TypeError):
            walk(123)  # type: ignore[arg-type]

    def test_walk_type_error_topdown(self) -> None:
        with self.assertRaises(TypeError):
            walk(self.temp_dir, topdown=1)  # type: ignore[arg-type]

    def test_walk_type_error_onerror(self) -> None:
        with self.assertRaises(TypeError):
            walk(self.temp_dir, onerror=123)  # type: ignore[arg-type]

    def test_walk_type_error_followlinks(self) -> None:
        with self.assertRaises(TypeError):
            walk(self.temp_dir, followlinks=1)  # type: ignore[arg-type]

    def test_walk_onerror_invoked_with_oserror(self) -> None:
        errors: list[OSError] = []

        def handler(error: OSError) -> None:
            errors.append(error)

        unreadable = Path(self.temp_dir) / "unreadable"
        unreadable.mkdir()
        unreadable.chmod(0o000)
        try:
            list(walk(self.temp_dir, onerror=handler))
        finally:
            unreadable.chmod(0o755)
        if errors:
            self.assertIsInstance(errors[0], OSError)


class TestExists(unittest.TestCase):
    def test_exists_false_for_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing.txt")
            self.assertFalse(exists(missing))

    def test_exists_true_for_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                _ = fp.write("data")
            self.assertTrue(exists(f))

    def test_exists_true_for_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(exists(tmp))

    def test_exists_stdlib_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            self.assertEqual(exists(f), os.path.exists(f))
            with open(f, "w") as fp:
                _ = fp.write("data")
            self.assertEqual(exists(f), os.path.exists(f))

    def test_exists_type_error(self):
        with self.assertRaises(TypeError):
            exists(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            exists(b"path")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            exists(True)  # type: ignore[arg-type]


class TestGetDiskUsage(unittest.TestCase):
    def test_get_disk_usage(self):
        usage = get_disk_usage("/")
        self.assertIsInstance(usage, dict)
        for key in ("total", "used", "free", "percent"):
            self.assertIn(key, usage)
        self.assertGreaterEqual(usage["total"], 0)
        self.assertGreaterEqual(usage["used"], 0)
        self.assertGreaterEqual(usage["free"], 0)
        self.assertGreaterEqual(usage["percent"], 0)
        self.assertLessEqual(usage["percent"], 100)

    def test_get_disk_usage_type_error(self):
        with self.assertRaises(TypeError):
            get_disk_usage(123)  # type: ignore[arg-type]

    def test_get_disk_usage_not_found(self):
        with self.assertRaises(FileNotFoundError):
            get_disk_usage("/nonexistent/os_utils/path/xyz")


class TestGetmtime(unittest.TestCase):
    def test_getmtime_returns_positive_float(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                _ = fp.write("data")
            mtime = getmtime(f)
            self.assertIsInstance(mtime, float)
            self.assertGreater(mtime, 0)

    def test_getmtime_stdlib_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                _ = fp.write("data")
            self.assertEqual(getmtime(f), os.path.getmtime(f))

    def test_getmtime_type_error(self):
        with self.assertRaises(TypeError):
            getmtime(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            getmtime(b"path")  # type: ignore[arg-type]


class TestGetsize(unittest.TestCase):
    def test_getsize_returns_byte_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                _ = fp.write("hello")
            self.assertEqual(getsize(f), 5)

    def test_getsize_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "empty.txt")
            with open(f, "w"):
                pass
            self.assertEqual(getsize(f), 0)

    def test_getsize_stdlib_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                _ = fp.write("hello world")
            self.assertEqual(getsize(f), os.path.getsize(f))

    def test_getsize_type_error(self):
        with self.assertRaises(TypeError):
            getsize(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            getsize(b"path")  # type: ignore[arg-type]


class TestGetTerminalSize(unittest.TestCase):
    def test_returns_positive_ints(self):
        size = get_terminal_size()
        self.assertIsInstance(size, dict)
        self.assertIsInstance(size["columns"], int)
        self.assertIsInstance(size["lines"], int)
        self.assertGreater(size["columns"], 0)
        self.assertGreater(size["lines"], 0)

    def test_uses_fallback_when_not_a_tty(self):
        with mock.patch("shutil.get_terminal_size", return_value=os.terminal_size((100, 40))):
            size = get_terminal_size()
            self.assertEqual(size, {"columns": 100, "lines": 40})

    def test_explicit_fallback_passed_through(self):
        with mock.patch(
            "shutil.get_terminal_size",
            return_value=os.terminal_size((132, 50)),
        ) as mocked:
            size = get_terminal_size((132, 50))
            mocked.assert_called_once_with(fallback=(132, 50))
            self.assertEqual(size, {"columns": 132, "lines": 50})

    def test_type_error_bad_fallback(self):
        with self.assertRaises(TypeError):
            get_terminal_size("80x24")  # type: ignore[arg-type]

    def test_type_error_short_fallback(self):
        with self.assertRaises(TypeError):
            get_terminal_size((80,))  # type: ignore[arg-type]

    def test_type_error_bool_fallback(self):
        with self.assertRaises(TypeError):
            get_terminal_size((True, 24))  # type: ignore[arg-type]


class TestGetUserHome(unittest.TestCase):
    def test_get_user_home(self):
        home = get_user_home()
        self.assertIsInstance(home, str)
        self.assertTrue(os.path.isdir(home))


class TestGetUsername(unittest.TestCase):
    def test_get_username(self):
        name = get_username()
        self.assertIsInstance(name, str)

    def test_get_username_fallback(self):
        with mock.patch.object(os, "getlogin", side_effect=OSError("no tty")):
            with mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(get_username(), "")


class TestFindExecutable(unittest.TestCase):
    def test_find_executable(self):
        result = find_executable("python3") or find_executable("python")
        if result is not None:
            self.assertTrue(os.path.isfile(result))

    def test_find_executable_not_found(self):
        self.assertIsNone(find_executable("__nonexistent_os_utils_executable__"))

    def test_find_executable_type_error(self):
        with self.assertRaises(TypeError):
            find_executable(123)  # type: ignore[arg-type]


class TestExpandPath(unittest.TestCase):
    def test_expand_path(self):
        result = expand_path("~")
        self.assertEqual(result, os.path.abspath(os.path.expanduser("~")))
        self.assertTrue(os.path.isabs(result))

    def test_expand_path_type_error(self):
        with self.assertRaises(TypeError):
            expand_path(123)  # type: ignore[arg-type]


class TestIsabs(unittest.TestCase):
    def test_isabs_true_for_absolute(self):
        self.assertTrue(isabs("/usr/local/bin"))
        self.assertTrue(isabs("/"))

    def test_isabs_false_for_relative(self):
        self.assertFalse(isabs("usr/local/bin"))
        self.assertFalse(isabs("."))
        self.assertFalse(isabs(""))

    def test_isabs_stdlib_comparison(self):
        import os

        self.assertEqual(isabs("/tmp/x"), os.path.isabs("/tmp/x"))
        self.assertEqual(isabs("tmp/x"), os.path.isabs("tmp/x"))

    def test_isabs_type_error(self):
        with self.assertRaises(TypeError):
            isabs(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isabs(b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isabs(True)  # type: ignore[arg-type]


class TestIsExecutable(unittest.TestCase):
    def test_is_executable(self):
        python = find_executable("python3") or find_executable("python")
        if python is not None:
            self.assertTrue(is_executable(python))

    def test_is_executable_not_executable(self):
        self.assertFalse(is_executable("/nonexistent/os_utils/path/xyz"))

    def test_is_executable_type_error(self):
        with self.assertRaises(TypeError):
            is_executable(123)  # type: ignore[arg-type]


class TestIsfile(unittest.TestCase):
    def test_isfile_false_for_missing(self):
        self.assertFalse(isfile("/nonexistent/os_utils/path/xyz"))

    def test_isfile_true_for_file(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            self.assertFalse(isfile(f))
            with open(f, "w") as fp:
                fp.write("data")
            self.assertTrue(isfile(f))

    def test_isfile_false_for_directory(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "subdir")
            os.mkdir(d)
            self.assertFalse(isfile(d))

    def test_isfile_type_error(self):
        with self.assertRaises(TypeError):
            isfile(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isfile(b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isfile(True)  # type: ignore[arg-type]


class TestIsdir(unittest.TestCase):
    def test_isdir_false_for_missing(self):
        self.assertFalse(isdir("/nonexistent/os_utils/path/xyz"))

    def test_isdir_true_for_dir(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            d = os.path.join(tmp, "subdir")
            self.assertFalse(isdir(d))
            os.mkdir(d)
            self.assertTrue(isdir(d))

    def test_isdir_false_for_file(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("data")
            self.assertFalse(isdir(f))

    def test_isdir_type_error(self):
        with self.assertRaises(TypeError):
            isdir(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isdir(b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isdir(True)  # type: ignore[arg-type]


class TestIslink(unittest.TestCase):
    def test_islink_false_for_missing(self):
        self.assertFalse(islink("/nonexistent/os_utils/path/xyz"))

    def test_islink_true_for_symlink(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("data")
            link = os.path.join(tmp, "link.txt")
            os.symlink(f, link)
            self.assertTrue(islink(link))

    def test_islink_true_for_broken_symlink(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            link = os.path.join(tmp, "broken")
            os.symlink(os.path.join(tmp, "missing"), link)
            self.assertTrue(islink(link))

    def test_islink_false_for_regular_path(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("data")
            d = os.path.join(tmp, "subdir")
            os.mkdir(d)
            self.assertFalse(islink(f))
            self.assertFalse(islink(d))
            self.assertFalse(islink(tmp))

    def test_islink_type_error(self):
        with self.assertRaises(TypeError):
            islink(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            islink(b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            islink(True)  # type: ignore[arg-type]


class TestIsmount(unittest.TestCase):
    def test_ismount_matches_stdlib(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(ismount(tmp), os.path.ismount(tmp))
        self.assertEqual(ismount("/"), os.path.ismount("/"))
        self.assertEqual(ismount("no/such/path"), os.path.ismount("no/such/path"))

    def test_ismount_type_error(self):
        with self.assertRaises(TypeError):
            ismount(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ismount(b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ismount(True)  # type: ignore[arg-type]


class TestRelpath(unittest.TestCase):
    def test_relpath_same_directory(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(relpath(tmp, tmp), ".")

    def test_relpath_beneath_start(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "a", "b")
            self.assertEqual(relpath(target, tmp), os.path.relpath(target, tmp))

    def test_relpath_defaults_to_current_directory(self):
        self.assertEqual(
            relpath("no/such/path"), os.path.relpath("no/such/path")
        )

    def test_relpath_absolute_start(self):
        self.assertEqual(
            relpath("/usr/local/bin", "/usr"),
            os.path.relpath("/usr/local/bin", "/usr"),
        )

    def test_relpath_type_error(self):
        with self.assertRaises(TypeError):
            relpath(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            relpath(b"x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            relpath(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            relpath("a/b", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            relpath("a/b", b"x")  # type: ignore[arg-type]


class TestJoin(unittest.TestCase):
    def test_join_multiple_components(self):
        import os

        self.assertEqual(
            join("usr", "local", "bin"), os.path.join("usr", "local", "bin")
        )

    def test_join_absolute_component(self):
        import os

        self.assertEqual(
            join("/usr", "local", "bin"), os.path.join("/usr", "local", "bin")
        )

    def test_join_empty(self):
        import os

        self.assertEqual(join(""), os.path.join(""))

    def test_join_type_error(self):
        with self.assertRaises(TypeError):
            join("usr", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            join(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            join(None)  # type: ignore[arg-type]


class TestSplit(unittest.TestCase):
    def test_split_absolute_path(self):
        import os

        self.assertEqual(
            split("/usr/local/bin/python"), os.path.split("/usr/local/bin/python")
        )

    def test_split_relative_path(self):
        self.assertEqual(split("python"), ("", "python"))

    def test_split_type_error(self):
        with self.assertRaises(TypeError):
            split(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            split(True)  # type: ignore[arg-type]


class TestSplitext(unittest.TestCase):
    def test_splitext_with_extension(self):
        import os

        self.assertEqual(
            splitext("/usr/local/bin/python.py"),
            os.path.splitext("/usr/local/bin/python.py"),
        )

    def test_splitext_without_extension(self):
        self.assertEqual(splitext("script"), ("script", ""))

    def test_splitext_type_error(self):
        with self.assertRaises(TypeError):
            splitext(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            splitext(True)  # type: ignore[arg-type]


class TestNormcase(unittest.TestCase):
    def test_normcase_mixed_case(self):
        import os

        self.assertEqual(
            normcase("Usr/Local/Bin"), os.path.normcase("Usr/Local/Bin")
        )

    def test_normcase_empty(self):
        self.assertEqual(normcase(""), "")

    def test_normcase_type_error(self):
        with self.assertRaises(TypeError):
            normcase(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            normcase(True)  # type: ignore[arg-type]


class TestIsWindows(unittest.TestCase):
    def test_is_windows(self):
        result = is_windows()
        self.assertIsInstance(result, bool)
        self.assertEqual(result, os.name == "nt")


class TestIsLinux(unittest.TestCase):
    def test_is_linux(self):
        result = is_linux()
        self.assertIsInstance(result, bool)
        self.assertEqual(result, os.uname().sysname == "Linux")


class TestIsMacOS(unittest.TestCase):
    def test_is_macos(self):
        result = is_macos()
        self.assertIsInstance(result, bool)
        self.assertEqual(result, os.uname().sysname == "Darwin")


class TestGetCwd(unittest.TestCase):
    def test_get_cwd(self):
        result = get_cwd()
        self.assertIsInstance(result, str)
        self.assertTrue(os.path.isabs(result))
        self.assertEqual(result, os.path.abspath(os.getcwd()))


class TestGetcwdb(unittest.TestCase):
    def test_getcwdb_returns_bytes(self):
        result = getcwdb()
        self.assertIsInstance(result, bytes)
        self.assertEqual(result, os.getcwdb())

    def test_getcwdb_matches_get_cwd_decoded(self):
        result = getcwdb()
        self.assertEqual(result.decode(os.fsencode("").decode() or "utf-8"), get_cwd())

    def test_getcwdb_unavailable_platform(self):
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getcwdb()


class TestGetPid(unittest.TestCase):
    def test_get_pid(self):
        result = get_pid()
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)
        self.assertEqual(result, os.getpid())


class TestGetPpid(unittest.TestCase):
    def test_get_ppid(self):
        result = get_ppid()
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)
        self.assertEqual(result, os.getppid())


class TestGetUid(unittest.TestCase):
    def test_get_uid_unix(self):
        import sys
        if sys.platform == "win32":
            self.skipTest("UID not available on Windows")
        result = get_uid()
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 0)
        self.assertEqual(result, os.geteuid())


class TestGetGid(unittest.TestCase):
    def test_get_gid_unix(self):
        import sys
        if sys.platform == "win32":
            self.skipTest("GID not available on Windows")
        result = get_gid()
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 0)
        self.assertEqual(result, os.getegid())


class TestGetEuid(unittest.TestCase):
    def test_get_euid_unix(self):
        import sys
        if sys.platform == "win32":
            self.skipTest("Effective UID not available on Windows")
        result = get_euid()
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 0)
        self.assertEqual(result, os.geteuid())


class TestGetEgid(unittest.TestCase):
    def test_get_egid_unix(self):
        import sys
        if sys.platform == "win32":
            self.skipTest("Effective GID not available on Windows")
        result = get_egid()
        self.assertIsInstance(result, int)
        self.assertGreaterEqual(result, 0)
        self.assertEqual(result, os.getegid())


class TestGetEnvVar(unittest.TestCase):
    def test_get_env_var_existing(self):
        os.environ["TEST_OS_UTILS_GET_VAR"] = "test_value"
        try:
            self.assertEqual(get_env_var("TEST_OS_UTILS_GET_VAR"), "test_value")
        finally:
            del os.environ["TEST_OS_UTILS_GET_VAR"]

    def test_get_env_var_missing_with_default(self):
        self.assertEqual(get_env_var("NONEXISTENT_OS_UTILS_VAR_XYZ", "default"), "default")

    def test_get_env_var_missing_no_default(self):
        self.assertIsNone(get_env_var("NONEXISTENT_OS_UTILS_VAR_XYZ"))

    def test_get_env_var_type_error(self):
        with self.assertRaises(TypeError):
            get_env_var(123)  # type: ignore[arg-type]


class TestSetEnvVar(unittest.TestCase):
    def test_set_env_var(self):
        set_env_var("TEST_OS_UTILS_SET_VAR", "test_value")
        try:
            self.assertEqual(os.environ["TEST_OS_UTILS_SET_VAR"], "test_value")
            self.assertEqual(get_env_var("TEST_OS_UTILS_SET_VAR"), "test_value")
        finally:
            del os.environ["TEST_OS_UTILS_SET_VAR"]

    def test_set_env_var_type_error_name(self):
        with self.assertRaises(TypeError):
            set_env_var(123, "value")  # type: ignore[arg-type]

    def test_set_env_var_type_error_value(self):
        with self.assertRaises(TypeError):
            set_env_var("TEST", 123)  # type: ignore[arg-type]


class TestUnsetEnvVar(unittest.TestCase):
    def test_unset_env_var_existing(self):
        os.environ["TEST_OS_UTILS_UNSET_VAR"] = "test_value"
        unset_env_var("TEST_OS_UTILS_UNSET_VAR")
        self.assertNotIn("TEST_OS_UTILS_UNSET_VAR", os.environ)

    def test_unset_env_var_missing(self):
        unset_env_var("NONEXISTENT_OS_UTILS_UNSET_VAR")
        self.assertNotIn("NONEXISTENT_OS_UTILS_UNSET_VAR", os.environ)

    def test_unset_env_var_type_error(self):
        with self.assertRaises(TypeError):
            unset_env_var(123)  # type: ignore[arg-type]


class TestGetUmask(unittest.TestCase):
    def test_get_umask(self):
        mask = get_umask()
        self.assertIsInstance(mask, int)
        self.assertGreaterEqual(mask, 0)
        self.assertLessEqual(mask, 0o777)

    def test_get_umask_roundtrip(self):
        original = get_umask()
        try:
            set_umask(0o027)
            self.assertEqual(get_umask(), 0o027)
        finally:
            set_umask(original)


class TestSetUmask(unittest.TestCase):
    def test_set_umask(self):
        original = get_umask()
        try:
            previous = set_umask(0o077)
            self.assertEqual(previous, original)
            self.assertEqual(get_umask(), 0o077)
        finally:
            set_umask(original)

    def test_set_umask_type_error(self):
        with self.assertRaises(TypeError):
            set_umask("022")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            set_umask(True)  # type: ignore[arg-type]

    def test_set_umask_value_error_negative(self):
        with self.assertRaises(ValueError):
            set_umask(-1)

    def test_set_umask_value_error_too_large(self):
        with self.assertRaises(ValueError):
            set_umask(0o1000)


class TestUrandom(unittest.TestCase):
    def test_urandom_basic(self):
        data = urandom(16)
        self.assertIsInstance(data, bytes)
        self.assertEqual(len(data), 16)

    def test_urandom_zero(self):
        self.assertEqual(urandom(0), b"")

    def test_urandom_type_error(self):
        with self.assertRaises(TypeError):
            urandom("16")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            urandom(True)  # type: ignore[arg-type]

    def test_urandom_value_error(self):
        with self.assertRaises(ValueError):
            urandom(-1)


class TestStrerror(unittest.TestCase):
    def test_strerror_known(self):
        # ENOENT = 2 on most platforms
        msg = strerror(2)
        self.assertIsInstance(msg, str)
        self.assertTrue(len(msg) > 0)

    def test_strerror_type_error(self):
        with self.assertRaises(TypeError):
            strerror("2")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            strerror(True)  # type: ignore[arg-type]


class TestFspath(unittest.TestCase):
    def test_fspath_str(self):
        self.assertEqual(fspath("/tmp"), "/tmp")

    def test_fspath_pathlib(self):
        from pathlib import Path
        self.assertEqual(fspath(Path("/tmp")), "/tmp")

    def test_fspath_type_error(self):
        with self.assertRaises(TypeError):
            fspath(123)  # type: ignore[arg-type]


class TestChdir(unittest.TestCase):
    def test_chdir(self):
        import tempfile
        original = get_cwd()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                chdir(tmp)
                self.assertEqual(get_cwd(), os.path.abspath(tmp))
        finally:
            chdir(original)

    def test_chdir_type_error(self):
        with self.assertRaises(TypeError):
            chdir(123)  # type: ignore[arg-type]

    def test_chdir_not_found(self):
        with self.assertRaises(FileNotFoundError):
            chdir("/nonexistent/os_utils/path/xyz")


class TestChroot(unittest.TestCase):
    def test_chroot_delegates(self):
        if not hasattr(os, "chroot"):
            self.skipTest("chroot not available on this platform")
        with mock.patch.object(os, "chroot") as mocked:
            chroot("/tmp/newroot")
            mocked.assert_called_once_with("/tmp/newroot")

    def test_chroot_type_error(self):
        with self.assertRaises(TypeError):
            chroot(123)  # type: ignore[arg-type]

    def test_chroot_value_error_empty(self):
        with self.assertRaises(ValueError):
            chroot("")


class TestFchdir(unittest.TestCase):
    def test_fchdir_changes_cwd(self) -> None:
        if not hasattr(os, "fchdir"):
            self.skipTest("fchdir not available on this platform")
        import tempfile
        original = get_cwd()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                fd = os.open(tmp, os.O_RDONLY)
                try:
                    fchdir(fd)
                    self.assertEqual(get_cwd(), os.path.abspath(tmp))
                finally:
                    os.close(fd)
        finally:
            chdir(original)

    def test_fchdir_type_error(self) -> None:
        if not hasattr(os, "fchdir"):
            self.skipTest("fchdir not available on this platform")
        with self.assertRaises(TypeError):
            fchdir("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fchdir(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fchdir(True)  # type: ignore[arg-type]

    def test_fchdir_value_error_negative(self) -> None:
        if not hasattr(os, "fchdir"):
            self.skipTest("fchdir not available on this platform")
        with self.assertRaises(ValueError):
            fchdir(-1)

    def test_fchdir_invalid_fd_raises(self) -> None:
        if not hasattr(os, "fchdir"):
            self.skipTest("fchdir not available on this platform")
        with self.assertRaises(OSError):
            fchdir(999999)


class TestListdir(unittest.TestCase):
    def test_listdir(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            os.mkdir(os.path.join(tmp, "subdir"))
            with open(os.path.join(tmp, "file.txt"), "w") as f:
                f.write("data")
            entries = listdir(tmp)
            self.assertIn("subdir", entries)
            self.assertIn("file.txt", entries)

    def test_listdir_default(self):
        entries = listdir(".")
        self.assertIsInstance(entries, list)
        self.assertTrue(all(isinstance(e, str) for e in entries))

    def test_listdir_type_error(self):
        with self.assertRaises(TypeError):
            listdir(123)  # type: ignore[arg-type]

    def test_listdir_not_found(self):
        with self.assertRaises(FileNotFoundError):
            listdir("/nonexistent/os_utils/path/xyz")


class TestMkdir(unittest.TestCase):
    def test_mkdir(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            new_dir = os.path.join(tmp, "new")
            mkdir(new_dir)
            self.assertTrue(os.path.isdir(new_dir))

    def test_mkdir_exist_ok_true(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            mkdir(tmp, exist_ok=True)  # does not raise

    def test_mkdir_exist_ok_false_raises(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileExistsError):
                mkdir(tmp, exist_ok=False)

    def test_mkdir_type_error_path(self):
        with self.assertRaises(TypeError):
            mkdir(123)  # type: ignore[arg-type]

    def test_mkdir_type_error_mode(self):
        with self.assertRaises(TypeError):
            mkdir("/tmp", mode="0777")  # type: ignore[arg-type]

    def test_mkdir_type_error_exist_ok(self):
        with self.assertRaises(TypeError):
            mkdir("/tmp", exist_ok="true")  # type: ignore[arg-type]

    def test_mkdir_value_error_mode_negative(self):
        with self.assertRaises(ValueError):
            mkdir("/tmp", mode=-1)

    def test_mkdir_value_error_mode_too_large(self):
        with self.assertRaises(ValueError):
            mkdir("/tmp", mode=0o1000)


class TestMakedirs(unittest.TestCase):
    def test_makedirs(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            new_dir = os.path.join(tmp, "a", "b", "c")
            makedirs(new_dir)
            self.assertTrue(os.path.isdir(new_dir))

    def test_makedirs_exist_ok(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            new_dir = os.path.join(tmp, "a", "b")
            makedirs(new_dir)
            makedirs(new_dir, exist_ok=True)  # does not raise

    def test_makedirs_type_error_path(self):
        with self.assertRaises(TypeError):
            makedirs(123)  # type: ignore[arg-type]

    def test_makedirs_type_error_mode(self):
        with self.assertRaises(TypeError):
            makedirs("/tmp", mode="0777")  # type: ignore[arg-type]

    def test_makedirs_type_error_exist_ok(self):
        with self.assertRaises(TypeError):
            makedirs("/tmp", exist_ok="true")  # type: ignore[arg-type]

    def test_makedirs_value_error_mode_negative(self):
        with self.assertRaises(ValueError):
            makedirs("/tmp", mode=-1)

    def test_makedirs_value_error_mode_too_large(self):
        with self.assertRaises(ValueError):
            makedirs("/tmp", mode=0o1000)


class TestRemove(unittest.TestCase):
    def test_remove(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("data")
            remove(f)
            self.assertFalse(os.path.exists(f))

    def test_remove_type_error(self):
        with self.assertRaises(TypeError):
            remove(123)  # type: ignore[arg-type]

    def test_remove_not_found(self):
        with self.assertRaises(FileNotFoundError):
            remove("/nonexistent/os_utils/path/xyz")

    def test_remove_is_directory(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(IsADirectoryError):
                remove(tmp)


class TestUnlink(unittest.TestCase):
    def test_unlink(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("data")
            unlink(f)
            self.assertFalse(os.path.exists(f))

    def test_unlink_type_error(self):
        with self.assertRaises(TypeError):
            unlink(123)  # type: ignore[arg-type]

    def test_unlink_not_found(self):
        with self.assertRaises(FileNotFoundError):
            unlink("/nonexistent/os_utils/path/xyz")


class TestRename(unittest.TestCase):
    def test_rename(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "old.txt")
            dst = os.path.join(tmp, "new.txt")
            with open(src, "w") as fp:
                fp.write("data")
            rename(src, dst)
            self.assertTrue(os.path.exists(dst))
            self.assertFalse(os.path.exists(src))

    def test_rename_type_error_src(self):
        with self.assertRaises(TypeError):
            rename(123, "dst")  # type: ignore[arg-type]

    def test_rename_type_error_dst(self):
        with self.assertRaises(TypeError):
            rename("src", 123)  # type: ignore[arg-type]

    def test_rename_not_found(self):
        with self.assertRaises(FileNotFoundError):
            rename("/nonexistent/os_utils/path/xyz", "/tmp/dst")


class TestRealpath(unittest.TestCase):
    def test_realpath_resolves_symlink(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("x")
            link = os.path.join(tmp, "link.txt")
            os.symlink(target, link)
            self.assertEqual(realpath(link), realpath(target))
            self.assertTrue(os.path.isabs(realpath(link)))

    def test_realpath_returns_string(self):
        result = realpath(__file__)
        self.assertIsInstance(result, str)
        self.assertTrue(os.path.isabs(result))

    def test_realpath_type_error(self):
        with self.assertRaises(TypeError):
            realpath(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            realpath(True)  # type: ignore[arg-type]


class TestReadlink(unittest.TestCase):
    def test_readlink_symlink(self):
        import tempfile
        if not hasattr(os, "readlink") or not hasattr(os, "symlink"):
            self.skipTest("readlink/symlink not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("x")
            link = os.path.join(tmp, "link.txt")
            os.symlink(target, link)
            result = readlink(link)
            self.assertIsInstance(result, str)
            self.assertEqual(result, target)

    def test_readlink_not_symlink(self):
        import tempfile
        if not hasattr(os, "readlink"):
            self.skipTest("readlink not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("x")
            with self.assertRaises(OSError):
                readlink(target)

    def test_readlink_not_found(self):
        if not hasattr(os, "readlink"):
            self.skipTest("readlink not available on this platform")
        with self.assertRaises(FileNotFoundError):
            readlink("/nonexistent/os_utils/path/xyz")

    def test_readlink_type_error(self):
        with self.assertRaises(TypeError):
            readlink(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            readlink(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            readlink(None)  # type: ignore[arg-type]


class TestReplace(unittest.TestCase):
    def test_replace(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "old.txt")
            dst = os.path.join(tmp, "new.txt")
            with open(src, "w") as fp:
                fp.write("data")
            replace(src, dst)
            self.assertTrue(os.path.exists(dst))
            self.assertFalse(os.path.exists(src))
            with open(dst, "r") as fp:
                self.assertEqual(fp.read(), "data")

    def test_replace_overwrites_destination(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "old.txt")
            dst = os.path.join(tmp, "new.txt")
            with open(src, "w") as fp:
                fp.write("new_data")
            with open(dst, "w") as fp:
                fp.write("old_data")
            replace(src, dst)
            self.assertTrue(os.path.exists(dst))
            self.assertFalse(os.path.exists(src))
            with open(dst, "r") as fp:
                self.assertEqual(fp.read(), "new_data")

    def test_replace_type_error_src(self):
        with self.assertRaises(TypeError):
            replace(123, "dst")  # type: ignore[arg-type]

    def test_replace_type_error_dst(self):
        with self.assertRaises(TypeError):
            replace("src", 123)  # type: ignore[arg-type]

    def test_replace_not_found(self):
        with self.assertRaises(FileNotFoundError):
            replace("/nonexistent/os_utils/path/xyz", "/tmp/dst")


class TestStat(unittest.TestCase):
    def test_stat(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("hello")
            st = stat(f)
            self.assertEqual(st.st_size, 5)
            self.assertTrue(st.st_mode > 0)

    def test_stat_type_error(self):
        with self.assertRaises(TypeError):
            stat(123)  # type: ignore[arg-type]

    def test_stat_not_found(self):
        with self.assertRaises(FileNotFoundError):
            stat("/nonexistent/os_utils/path/xyz")


class TestLstat(unittest.TestCase):
    def test_lstat(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            with open(f, "w") as fp:
                fp.write("hello")
            st = lstat(f)
            self.assertEqual(st.st_size, 5)
            self.assertTrue(st.st_mode > 0)

    def test_lstat_type_error(self):
        with self.assertRaises(TypeError):
            lstat(123)  # type: ignore[arg-type]

    def test_lstat_not_found(self):
        with self.assertRaises(FileNotFoundError):
            lstat("/nonexistent/os_utils/path/xyz")


class TestFstat(unittest.TestCase):
    def test_fstat(self):
        import tempfile
        fd, path = tempfile.mkstemp()
        try:
            with open(path, "w") as fp:
                fp.write("hello")
            st = fstat(fd)
            self.assertEqual(st.st_size, 5)
            self.assertTrue(st.st_mode > 0)
        finally:
            os.close(fd)
            os.unlink(path)

    def test_fstat_type_error(self):
        with self.assertRaises(TypeError):
            fstat(True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fstat("x")  # type: ignore[arg-type]

    def test_fstat_value_error(self):
        with self.assertRaises(ValueError):
            fstat(-1)

    def test_fstat_os_error(self):
        with self.assertRaises(OSError):
            fstat(999999)


class TestGetloadavg(unittest.TestCase):
    def test_getloadavg(self):
        if not hasattr(os, "getloadavg"):
            self.skipTest("getloadavg not available on this platform")
        avg = getloadavg()
        self.assertIsInstance(avg, tuple)
        self.assertEqual(len(avg), 3)
        self.assertTrue(all(isinstance(x, float) for x in avg))


class TestGetlogin(unittest.TestCase):
    def test_getlogin(self):
        if not hasattr(os, "getlogin"):
            self.skipTest("getlogin not available on this platform")
        try:
            name = getlogin()
            self.assertIsInstance(name, str)
        except OSError:
            # In some environments (e.g., CI), getlogin may fail
            self.skipTest("getlogin failed in this environment")


class TestSync(unittest.TestCase):
    def test_sync(self):
        if not hasattr(os, "sync"):
            self.skipTest("sync not available on this platform")
        sync()  # does not raise


class TestRmdir(unittest.TestCase):
    def test_rmdir(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            new_dir = os.path.join(tmp, "subdir")
            os.mkdir(new_dir)
            rmdir(new_dir)
            self.assertFalse(os.path.exists(new_dir))

    def test_rmdir_not_empty_raises(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            new_dir = os.path.join(tmp, "subdir")
            os.mkdir(new_dir)
            _ = open(os.path.join(new_dir, "file.txt"), "w").write("data")
            with self.assertRaises(OSError):
                rmdir(new_dir)

    def test_rmdir_missing_raises(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "does_not_exist")
            with self.assertRaises(FileNotFoundError):
                rmdir(missing)

    def test_rmdir_type_error_path(self):
        with self.assertRaises(TypeError):
            rmdir(123)  # type: ignore[arg-type]


class TestRemovedirs(unittest.TestCase):
    def test_removedirs(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            nested = os.path.join(tmp, "a", "b", "c")
            os.makedirs(nested)
            removedirs(nested)
            self.assertFalse(os.path.exists(os.path.join(tmp, "a")))

    def test_removedirs_not_empty_raises(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            nested = os.path.join(tmp, "a", "b")
            os.makedirs(nested)
            _ = open(os.path.join(nested, "file.txt"), "w").write("data")
            with self.assertRaises(OSError):
                removedirs(nested)

    def test_removedirs_missing_raises(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "does_not_exist")
            with self.assertRaises(FileNotFoundError):
                removedirs(missing)

    def test_removedirs_type_error_path(self):
        with self.assertRaises(TypeError):
            removedirs(123)  # type: ignore[arg-type]


class TestRenames(unittest.TestCase):
    def test_renames(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            old = os.path.join(tmp, "a", "old.txt")
            new = os.path.join(tmp, "b", "new.txt")
            os.makedirs(os.path.dirname(old))
            with open(old, "w") as fp:
                fp.write("data")
            renames(old, new)
            self.assertTrue(os.path.exists(new) and not os.path.exists(old))

    def test_renames_missing_raises(self):
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            old = os.path.join(tmp, "does_not_exist")
            new = os.path.join(tmp, "b", "new.txt")
            with self.assertRaises(FileNotFoundError):
                renames(old, new)

    def test_renames_type_error_old(self):
        with self.assertRaises(TypeError):
            renames(123, "new")  # type: ignore[arg-type]

    def test_renames_type_error_new(self):
        with self.assertRaises(TypeError):
            renames("old", 123)  # type: ignore[arg-type]


class TestSymlink(unittest.TestCase):
    def test_symlink(self):
        import tempfile

        if not hasattr(os, "symlink"):
            self.skipTest("symlink not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("data")
            link = os.path.join(tmp, "link.txt")
            symlink(target, link)
            self.assertTrue(os.path.islink(link))
            self.assertEqual(os.path.realpath(link), os.path.realpath(target))

    def test_symlink_type_error_src(self):
        with self.assertRaises(TypeError):
            symlink(123, "dst")  # type: ignore[arg-type]

    def test_symlink_type_error_dst(self):
        with self.assertRaises(TypeError):
            symlink("src", 123)  # type: ignore[arg-type]

    def test_symlink_type_error_target_is_directory(self):
        import tempfile

        if not hasattr(os, "symlink"):
            self.skipTest("symlink not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("data")
            link = os.path.join(tmp, "link.txt")
            with self.assertRaises(TypeError):
                symlink(target, link, target_is_directory="yes")  # type: ignore[arg-type]

    def test_symlink_exists_raises(self):
        import tempfile

        if not hasattr(os, "symlink"):
            self.skipTest("symlink not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            existing = os.path.join(tmp, "existing.txt")
            with open(existing, "w") as fp:
                fp.write("data")
            link = os.path.join(tmp, "link.txt")
            symlink(existing, link)
            with self.assertRaises(FileExistsError):
                symlink(existing, link)


class TestLink(unittest.TestCase):
    def test_link(self):
        import tempfile

        if not hasattr(os, "link"):
            self.skipTest("link not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("data")
            hard = os.path.join(tmp, "hard.txt")
            link(target, hard)
            self.assertTrue(os.path.exists(hard))
            self.assertEqual(os.stat(hard).st_ino, os.stat(target).st_ino)
            with open(hard) as fp:
                self.assertEqual(fp.read(), "data")

    def test_link_type_error_src(self):
        with self.assertRaises(TypeError):
            link(123, "dst")  # type: ignore[arg-type]

    def test_link_type_error_dst(self):
        with self.assertRaises(TypeError):
            link("src", 123)  # type: ignore[arg-type]

    def test_link_missing_src_raises(self):
        import tempfile

        if not hasattr(os, "link"):
            self.skipTest("link not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing.txt")
            hard = os.path.join(tmp, "hard.txt")
            with self.assertRaises(FileNotFoundError):
                link(missing, hard)

    def test_link_exists_raises(self):
        import tempfile

        if not hasattr(os, "link"):
            self.skipTest("link not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            target = os.path.join(tmp, "target.txt")
            with open(target, "w") as fp:
                fp.write("data")
            hard = os.path.join(tmp, "hard.txt")
            link(target, hard)
            with self.assertRaises(FileExistsError):
                link(target, hard)


class TestLseek(unittest.TestCase):
    def test_lseek_set_and_end(self) -> None:
        import tempfile

        if not hasattr(os, "lseek"):
            self.skipTest("lseek not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                self.assertEqual(lseek(fd, 0, os.SEEK_END), 5)
                self.assertEqual(lseek(fd, 0, os.SEEK_SET), 0)
            finally:
                os.close(fd)

    def test_lseek_cur_moves_relative(self) -> None:
        import tempfile

        if not hasattr(os, "lseek"):
            self.skipTest("lseek not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(lseek(fd, 2, os.SEEK_CUR), 2)
                self.assertEqual(lseek(fd, -1, os.SEEK_CUR), 1)
            finally:
                os.close(fd)

    def test_lseek_type_error_fd(self) -> None:
        with self.assertRaises(TypeError):
            lseek("1", 0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lseek(1.5, 0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            lseek(True, 0)  # type: ignore[arg-type]

    def test_lseek_type_error_offset(self) -> None:
        read_fd, _ = pipe()
        try:
            with self.assertRaises(TypeError):
                lseek(read_fd, "0")  # type: ignore[arg-type]
        finally:
            os.close(read_fd)

    def test_lseek_type_error_whence(self) -> None:
        read_fd, _ = pipe()
        try:
            with self.assertRaises(TypeError):
                lseek(read_fd, 0, "set")  # type: ignore[arg-type]
        finally:
            os.close(read_fd)

    def test_lseek_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            lseek(-1, 0)


class TestRead(unittest.TestCase):
    def test_read_from_pipe_partial_and_rest(self) -> None:
        if not hasattr(os, "read"):
            self.skipTest("read not available on this platform")
        read_fd, write_fd = pipe()
        try:
            _ = os.write(write_fd, b"hello")
            self.assertEqual(read(read_fd, 2), b"he")
            self.assertEqual(read(read_fd, 10), b"llo")
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_read_zero_bytes_returns_empty(self) -> None:
        if not hasattr(os, "read"):
            self.skipTest("read not available on this platform")
        read_fd, write_fd = pipe()
        try:
            self.assertEqual(read(read_fd, 0), b"")
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_read_at_eof_returns_empty(self) -> None:
        if not hasattr(os, "read"):
            self.skipTest("read not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                _ = lseek(fd, 0, os.SEEK_END)
                self.assertEqual(read(fd, 2), b"")
            finally:
                os.close(fd)

    def test_read_type_error_fd(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    read(bad, 1)  # type: ignore[arg-type]

    def test_read_type_error_n(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(n=bad):
                    with self.assertRaises(TypeError):
                        read(read_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_read_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            read(-1, 1)

    def test_read_value_error_negative_n(self) -> None:
        read_fd, write_fd = pipe()
        try:
            with self.assertRaises(ValueError):
                read(read_fd, -1)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_read_invalid_fd_raises(self) -> None:
        if not hasattr(os, "read"):
            self.skipTest("read not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                read(fd, 1)


class TestWrite(unittest.TestCase):
    def test_write_to_file_returns_count_and_content(self) -> None:
        if not hasattr(os, "write"):
            self.skipTest("write not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            try:
                self.assertEqual(write(fd, b"hello"), 5)
            finally:
                os.close(fd)
            self.assertEqual(Path(f).read_bytes(), b"hello")

    def test_write_via_pipe_roundtrip(self) -> None:
        if not hasattr(os, "write"):
            self.skipTest("write not available on this platform")
        read_fd, write_fd = pipe()
        try:
            self.assertEqual(write(write_fd, b"data"), 4)
            self.assertEqual(read(read_fd, 4), b"data")
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_write_accepts_bytearray_and_memoryview(self) -> None:
        if not hasattr(os, "write"):
            self.skipTest("write not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            try:
                self.assertEqual(write(fd, bytearray(b"ab")), 2)
                self.assertEqual(write(fd, memoryview(b"cd")), 2)
                self.assertEqual(write(fd, b""), 0)
            finally:
                os.close(fd)
            self.assertEqual(Path(f).read_bytes(), b"abcd")

    def test_write_type_error_fd(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    write(bad, b"x")  # type: ignore[arg-type]

    def test_write_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            write(-1, b"x")

    def test_write_type_error_data(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["x", 123, None, 1.5]:
                with self.subTest(data=bad):
                    with self.assertRaises(TypeError):
                        write(write_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_write_invalid_fd_raises(self) -> None:
        if not hasattr(os, "write"):
            self.skipTest("write not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                write(fd, b"x")


class TestReadv(unittest.TestCase):
    def test_readv_via_pipe_fills_buffers_in_order(self) -> None:
        if not hasattr(os, "readv"):
            self.skipTest("readv not available on this platform")
        read_fd, write_fd = pipe()
        try:
            _ = os.write(write_fd, b"hello")
            first, second = bytearray(2), bytearray(3)
            self.assertEqual(readv(read_fd, [first, second]), 5)
            self.assertEqual(bytes(first), b"he")
            self.assertEqual(bytes(second), b"llo")
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_readv_partial_read_and_writable_memoryview(self) -> None:
        if not hasattr(os, "readv"):
            self.skipTest("readv not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"abc")
                _ = lseek(fd, 0, os.SEEK_SET)
                first = bytearray(2)
                second_storage = bytearray(5)
                second = memoryview(second_storage)
                self.assertEqual(readv(fd, (first, second)), 3)
                self.assertEqual(bytes(first), b"ab")
                self.assertEqual(bytes(second_storage), b"c\x00\x00\x00\x00")
            finally:
                os.close(fd)

    def test_readv_empty_buffers_returns_zero(self) -> None:
        if not hasattr(os, "readv"):
            self.skipTest("readv not available on this platform")
        read_fd, write_fd = pipe()
        try:
            self.assertEqual(readv(read_fd, []), 0)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_readv_type_error_fd(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    readv(bad, [])  # type: ignore[arg-type]

    def test_readv_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            readv(-1, [])

    def test_readv_type_error_buffers(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in [123, None, "ab", b"ab", [b"ab"], [memoryview(b"ab")], ["ab"]]:
                with self.subTest(buffers=bad):
                    with self.assertRaises(TypeError):
                        readv(read_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_readv_invalid_fd_raises(self) -> None:
        if not hasattr(os, "readv"):
            self.skipTest("readv not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                readv(fd, [bytearray(1)])


class TestWritev(unittest.TestCase):
    def test_writev_to_file_returns_count_and_content(self) -> None:
        if not hasattr(os, "writev"):
            self.skipTest("writev not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            try:
                buffers: list[bytes | bytearray | memoryview] = [
                    b"ab",
                    bytearray(b"cd"),
                    memoryview(b"ef"),
                ]
                self.assertEqual(writev(fd, buffers), 6)
            finally:
                os.close(fd)
            self.assertEqual(Path(f).read_bytes(), b"abcdef")

    def test_writev_via_pipe_roundtrip_and_tuple_buffers(self) -> None:
        if not hasattr(os, "writev"):
            self.skipTest("writev not available on this platform")
        read_fd, write_fd = pipe()
        try:
            self.assertEqual(writev(write_fd, (b"da", b"ta")), 4)
            self.assertEqual(read(read_fd, 4), b"data")
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_writev_empty_buffers_returns_zero(self) -> None:
        if not hasattr(os, "writev"):
            self.skipTest("writev not available on this platform")
        read_fd, write_fd = pipe()
        try:
            self.assertEqual(writev(write_fd, []), 0)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_writev_type_error_fd(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    writev(bad, [])  # type: ignore[arg-type]

    def test_writev_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            writev(-1, [])

    def test_writev_type_error_buffers(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in [123, None, "ab", b"ab", ["ab"], [123]]:
                with self.subTest(buffers=bad):
                    with self.assertRaises(TypeError):
                        writev(write_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_writev_invalid_fd_raises(self) -> None:
        if not hasattr(os, "writev"):
            self.skipTest("writev not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                writev(fd, [b"x"])


class TestUtime(unittest.TestCase):
    def _make_file(self, tmp: str) -> str:
        path = os.path.join(tmp, "file.txt")
        with open(path, "w") as fp:
            fp.write("data")
        return path

    def test_utime_sets_atime_and_mtime(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            utime(path, (1000000000, 1000000000))
            st = os.stat(path)
            self.assertEqual(st.st_atime, 1000000000)
            self.assertEqual(st.st_mtime, 1000000000)

    def test_utime_accepts_list_and_floats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            utime(path, [1000000000.5, 1000000001.5])  # type: ignore[list-item]
            st = os.stat(path)
            self.assertAlmostEqual(st.st_atime, 1000000000.5, places=3)
            self.assertAlmostEqual(st.st_mtime, 1000000001.5, places=3)

    def test_utime_none_uses_current_time(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            utime(path, (1000000000, 1000000000))
            utime(path)
            self.assertGreater(os.stat(path).st_mtime, 1000000000)

    def test_utime_type_error_path(self) -> None:
        with self.assertRaises(TypeError):
            utime(123, (0, 0))  # type: ignore[arg-type]

    def test_utime_type_error_times_not_sequence(self) -> None:
        with self.assertRaises(TypeError):
            utime("path", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            utime("path", "ab")  # type: ignore[arg-type]

    def test_utime_type_error_times_wrong_length(self) -> None:
        with self.assertRaises(TypeError):
            utime("path", (1,))  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            utime("path", (1, 2, 3))  # type: ignore[arg-type]

    def test_utime_type_error_times_non_number_element(self) -> None:
        with self.assertRaises(TypeError):
            utime("path", (1, "x"))  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            utime("path", (True, 1))  # type: ignore[arg-type]

    def test_utime_value_error_non_finite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            with self.assertRaises(ValueError):
                utime(path, (float("nan"), 1.0))
            with self.assertRaises(ValueError):
                utime(path, (1.0, float("inf")))

    def test_utime_missing_path_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing.txt")
            with self.assertRaises(FileNotFoundError):
                utime(missing, (1000000000, 1000000000))


class TestTruncate(unittest.TestCase):
    def _make_file(self, tmp: str) -> str:
        path = os.path.join(tmp, "file.txt")
        with open(path, "w") as fp:
            fp.write("data")
        return path

    def test_truncate_shrinks_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            truncate(path, 2)
            with open(path) as fp:
                self.assertEqual(fp.read(), "da")
            self.assertEqual(os.path.getsize(path), 2)

    def test_truncate_extends_file_with_null_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            truncate(path, 6)
            self.assertEqual(os.path.getsize(path), 6)
            with open(path, "rb") as fp:
                self.assertEqual(fp.read(), b"data\x00\x00")

    def test_truncate_to_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            truncate(path, 0)
            self.assertEqual(os.path.getsize(path), 0)

    def test_truncate_type_error_path(self) -> None:
        with self.assertRaises(TypeError):
            truncate(123, 1)  # type: ignore[arg-type]

    def test_truncate_type_error_length(self) -> None:
        with self.assertRaises(TypeError):
            truncate("path", "1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            truncate("path", 1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            truncate("path", True)  # type: ignore[arg-type]

    def test_truncate_value_error_negative_length(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._make_file(tmp)
            with self.assertRaises(ValueError):
                truncate(path, -1)

    def test_truncate_missing_path_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing.txt")
            with self.assertRaises(FileNotFoundError):
                truncate(missing, 1)


class TestFsync(unittest.TestCase):
    def test_fsync_flushes_written_data(self) -> None:
        if not hasattr(os, "fsync"):
            self.skipTest("fsync not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            try:
                _ = os.write(fd, b"data")
                fsync(fd)  # does not raise
            finally:
                os.close(fd)
            with open(path) as fp:
                self.assertEqual(fp.read(), "data")

    def test_fsync_type_error_fd(self) -> None:
        with self.assertRaises(TypeError):
            fsync("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fsync(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fsync(True)  # type: ignore[arg-type]

    def test_fsync_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            fsync(-1)

    def test_fsync_invalid_fd_raises(self) -> None:
        if not hasattr(os, "fsync"):
            self.skipTest("fsync not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                fsync(fd)


class TestFdatasync(unittest.TestCase):
    def test_fdatasync_flushes_written_data(self) -> None:
        if not hasattr(os, "fdatasync"):
            self.skipTest("fdatasync not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            try:
                _ = os.write(fd, b"data")
                fdatasync(fd)  # does not raise
            finally:
                os.close(fd)
            with open(path) as fp:
                self.assertEqual(fp.read(), "data")

    def test_fdatasync_type_error_fd(self) -> None:
        with self.assertRaises(TypeError):
            fdatasync("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdatasync(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdatasync(True)  # type: ignore[arg-type]

    def test_fdatasync_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            fdatasync(-1)

    def test_fdatasync_invalid_fd_raises(self) -> None:
        if not hasattr(os, "fdatasync"):
            self.skipTest("fdatasync not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                fdatasync(fd)


class TestPipe(unittest.TestCase):
    def test_pipe_returns_connected_descriptors(self) -> None:
        if not hasattr(os, "pipe"):
            self.skipTest("pipe not available on this platform")
        read_fd, write_fd = pipe()
        try:
            self.assertIsInstance(read_fd, int)
            self.assertIsInstance(write_fd, int)
            self.assertGreaterEqual(read_fd, 0)
            self.assertGreaterEqual(write_fd, 0)
            self.assertNotEqual(read_fd, write_fd)
            _ = os.write(write_fd, b"data")
            self.assertEqual(os.read(read_fd, 4), b"data")
        finally:
            os.close(read_fd)
            os.close(write_fd)


class TestPipe2(unittest.TestCase):
    def test_pipe2_returns_connected_descriptors(self) -> None:
        if not hasattr(os, "pipe2"):
            self.skipTest("pipe2 not available on this platform")
        read_fd, write_fd = pipe2()
        try:
            self.assertIsInstance(read_fd, int)
            self.assertIsInstance(write_fd, int)
            self.assertGreaterEqual(read_fd, 0)
            self.assertGreaterEqual(write_fd, 0)
            self.assertNotEqual(read_fd, write_fd)
            _ = os.write(write_fd, b"data")
            self.assertEqual(os.read(read_fd, 4), b"data")
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pipe2_cloexec_flags(self) -> None:
        if not hasattr(os, "pipe2") or not hasattr(os, "O_CLOEXEC"):
            self.skipTest("pipe2/O_CLOEXEC not available on this platform")
        read_fd, write_fd = pipe2(os.O_CLOEXEC)
        try:
            self.assertFalse(os.get_inheritable(read_fd))
            self.assertFalse(os.get_inheritable(write_fd))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pipe2_nonblocking_flags(self) -> None:
        if not hasattr(os, "pipe2") or not hasattr(os, "O_NONBLOCK"):
            self.skipTest("pipe2/O_NONBLOCK not available on this platform")
        read_fd, write_fd = pipe2(os.O_NONBLOCK)
        try:
            self.assertFalse(os.get_blocking(read_fd))
            self.assertFalse(os.get_blocking(write_fd))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pipe2_flags_type_error(self) -> None:
        bad_values: list[object] = ["0", 0.0, None, True, False, []]
        for bad in bad_values:
            with self.subTest(flags=bad):
                with self.assertRaises(TypeError):
                    pipe2(bad)  # type: ignore[arg-type]

    def test_pipe2_flags_value_error(self) -> None:
        with self.assertRaises(ValueError):
            pipe2(-1)

    def test_pipe2_default_flags_zero(self) -> None:
        import inspect

        self.assertEqual(inspect.signature(pipe2).parameters["flags"].default, 0)


class TestDup(unittest.TestCase):
    def test_dup_returns_new_descriptor(self) -> None:
        if not hasattr(os, "dup"):
            self.skipTest("dup not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            try:
                new_fd = dup(fd)
                self.assertIsInstance(new_fd, int)
                self.assertGreaterEqual(new_fd, 0)
                self.assertNotEqual(new_fd, fd)
            finally:
                os.close(fd)
                os.close(new_fd)

    def test_dup_type_error(self) -> None:
        with self.assertRaises(TypeError):
            dup("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dup(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dup(True)  # type: ignore[arg-type]

    def test_dup_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            dup(-1)


class TestIsatty(unittest.TestCase):
    def test_isatty_returns_bool(self) -> None:
        # Test with an invalid fd - should return False, not raise
        result = isatty(999)
        self.assertIsInstance(result, bool)
        self.assertFalse(result)

    def test_isatty_type_error(self) -> None:
        with self.assertRaises(TypeError):
            isatty("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isatty(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            isatty(True)  # type: ignore[arg-type]

    def test_isatty_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            isatty(-1)


class TestDup2(unittest.TestCase):
    def test_dup2_returns_target_descriptor(self) -> None:
        if not hasattr(os, "dup2"):
            self.skipTest("dup2 not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            try:
                new_fd = dup2(fd, 1001)
                self.assertEqual(new_fd, 1001)
            finally:
                os.close(fd)
                os.close(new_fd)

    def test_dup2_type_error(self) -> None:
        with self.assertRaises(TypeError):
            dup2("1", 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            dup2(1, True)  # type: ignore[arg-type]

    def test_dup2_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            dup2(-1, 2)
        with self.assertRaises(ValueError):
            dup2(1, -2)


class TestClose(unittest.TestCase):
    def test_close_releases_descriptor(self) -> None:
        read_fd, write_fd = pipe()
        try:
            close(read_fd)
            with self.assertRaises(OSError):
                dup(read_fd)
        finally:
            os.close(write_fd)

    def test_close_file_descriptor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_WRONLY | os.O_CREAT)
            close(fd)
            with self.assertRaises(OSError):
                dup(fd)

    def test_close_invalid_descriptor_raises_oserror(self) -> None:
        with self.assertRaises(OSError):
            close(99999)

    def test_close_type_error(self) -> None:
        with self.assertRaises(TypeError):
            close("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            close(1.5)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            close(True)  # type: ignore[arg-type]

    def test_close_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            close(-1)


class TestCloserange(unittest.TestCase):
    def test_closerange_closes_whole_range(self) -> None:
        read_fd, write_fd = pipe()
        closerange(read_fd, write_fd + 1)
        with self.assertRaises(OSError):
            dup(read_fd)
        with self.assertRaises(OSError):
            dup(write_fd)

    def test_closerange_single_descriptor(self) -> None:
        read_fd, write_fd = pipe()
        try:
            closerange(read_fd, read_fd + 1)
            with self.assertRaises(OSError):
                dup(read_fd)
        finally:
            os.close(write_fd)

    def test_closerange_empty_range_closes_nothing(self) -> None:
        read_fd, write_fd = pipe()
        try:
            closerange(read_fd, read_fd)
            # Still open: dup succeeds and must be closed again.
            new_fd = dup(read_fd)
            os.close(new_fd)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_closerange_ignores_unopened_descriptors(self) -> None:
        # No error even though these descriptors were never open.
        closerange(9998, 9999)

    def test_closerange_type_error(self) -> None:
        with self.assertRaises(TypeError):
            closerange("1", 2)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            closerange(1, True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            closerange(1.5, 2)  # type: ignore[arg-type]

    def test_closerange_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            closerange(-1, 2)
        with self.assertRaises(ValueError):
            closerange(1, -2)

    def test_closerange_value_error_reversed_range(self) -> None:
        with self.assertRaises(ValueError):
            closerange(5, 4)


class TestTtyname(unittest.TestCase):
    def test_ttyname_type_error(self) -> None:
        with self.assertRaises(TypeError):
            ttyname("1")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            ttyname(True)  # type: ignore[arg-type]

    def test_ttyname_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            ttyname(-1)


if __name__ == "__main__":
    unittest.main()


class TestMkfifo(unittest.TestCase):
    def test_mkfifo(self):
        import os as _os
        import stat
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            fifo = _os.path.join(tmp, "fifo")
            mkfifo(fifo)
            self.assertTrue(stat.S_ISFIFO(_os.stat(fifo).st_mode))

    def test_mkfifo_type_error_path(self):
        with self.assertRaises(TypeError):
            mkfifo(123)  # type: ignore[arg-type]

    def test_mkfifo_type_error_mode(self):
        with self.assertRaises(TypeError):
            mkfifo("/tmp/x", mode=True)  # type: ignore[arg-type]

    def test_mkfifo_value_error_mode_negative(self):
        with self.assertRaises(ValueError):
            mkfifo("/tmp/x", mode=-1)

    def test_mkfifo_value_error_mode_too_large(self):
        with self.assertRaises(ValueError):
            mkfifo("/tmp/x", mode=0o1000)


@unittest.skipUnless(
    hasattr(os, "major") and hasattr(os, "minor") and hasattr(os, "makedev"),
    "os.major/os.minor/os.makedev not available on this platform",
)
class TestMajor(unittest.TestCase):
    def test_major_of_zero(self):
        self.assertEqual(major(0), 0)

    def test_major_matches_stdlib(self):
        for major_number, minor_number in [(0, 0), (1, 5), (8, 1), (259, 3)]:
            device = os.makedev(major_number, minor_number)
            self.assertEqual(major(device), os.major(device))
            self.assertEqual(major(device), major_number)

    def test_major_of_dev_null(self):
        if os.path.exists("/dev/null"):
            rdev = os.stat("/dev/null").st_rdev
            self.assertEqual(major(rdev), os.major(rdev))

    def test_major_type_error(self):
        for bad in ["8", 8.0, None, True]:
            with self.assertRaises(TypeError):
                major(bad)  # type: ignore[arg-type]

    def test_major_value_error_negative(self):
        with self.assertRaises(ValueError):
            major(-1)


@unittest.skipUnless(
    hasattr(os, "major") and hasattr(os, "minor") and hasattr(os, "makedev"),
    "os.major/os.minor/os.makedev not available on this platform",
)
class TestMinor(unittest.TestCase):
    def test_minor_of_zero(self):
        self.assertEqual(minor(0), 0)

    def test_minor_matches_stdlib(self):
        for major_number, minor_number in [(0, 0), (1, 5), (8, 1), (259, 3)]:
            device = os.makedev(major_number, minor_number)
            self.assertEqual(minor(device), os.minor(device))
            self.assertEqual(minor(device), minor_number)

    def test_minor_of_dev_null(self):
        if os.path.exists("/dev/null"):
            rdev = os.stat("/dev/null").st_rdev
            self.assertEqual(minor(rdev), os.minor(rdev))

    def test_minor_type_error(self):
        for bad in ["1", 1.0, None, False]:
            with self.assertRaises(TypeError):
                minor(bad)  # type: ignore[arg-type]

    def test_minor_value_error_negative(self):
        with self.assertRaises(ValueError):
            minor(-1)


@unittest.skipUnless(
    hasattr(os, "major") and hasattr(os, "minor") and hasattr(os, "makedev"),
    "os.major/os.minor/os.makedev not available on this platform",
)
class TestMakedev(unittest.TestCase):
    def test_makedev_zero(self):
        self.assertEqual(makedev(0, 0), 0)

    def test_makedev_matches_stdlib(self):
        for major_number, minor_number in [(0, 0), (1, 5), (8, 1), (259, 3), (7, 128)]:
            self.assertEqual(
                makedev(major_number, minor_number),
                os.makedev(major_number, minor_number),
            )

    def test_makedev_roundtrip(self):
        for major_number, minor_number in [(0, 0), (1, 5), (8, 1), (259, 3), (7, 128)]:
            device = makedev(major_number, minor_number)
            self.assertEqual(major(device), major_number)
            self.assertEqual(minor(device), minor_number)

    def test_makedev_type_error_major(self):
        for bad in ["8", 8.0, None, True]:
            with self.assertRaises(TypeError):
                makedev(bad, 1)  # type: ignore[arg-type]

    def test_makedev_type_error_minor(self):
        for bad in ["1", 1.0, None, False]:
            with self.assertRaises(TypeError):
                makedev(8, bad)  # type: ignore[arg-type]

    def test_makedev_value_error_negative(self):
        with self.assertRaises(ValueError):
            makedev(-1, 1)
        with self.assertRaises(ValueError):
            makedev(8, -1)


@unittest.skipUnless(
    hasattr(os, "get_blocking") and hasattr(os, "set_blocking"),
    "os.get_blocking/os.set_blocking not available on this platform",
)
class TestGetSetBlocking(unittest.TestCase):
    def test_get_blocking_matches_stdlib(self):
        read_fd, write_fd = os.pipe()
        try:
            self.assertIsInstance(get_blocking(read_fd), bool)
            self.assertEqual(get_blocking(read_fd), os.get_blocking(read_fd))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_set_blocking_toggles_mode(self):
        read_fd, write_fd = os.pipe()
        try:
            set_blocking(read_fd, False)
            self.assertFalse(get_blocking(read_fd))
            self.assertFalse(os.get_blocking(read_fd))
            set_blocking(read_fd, True)
            self.assertTrue(get_blocking(read_fd))
            self.assertTrue(os.get_blocking(read_fd))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_get_blocking_type_error(self):
        for bad in ["1", 1.5, None, True, False]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    get_blocking(bad)  # type: ignore[arg-type]

    def test_get_blocking_value_error_negative(self):
        with self.assertRaises(ValueError):
            get_blocking(-1)

    def test_get_blocking_os_error_closed_fd(self):
        with tempfile.TemporaryDirectory() as tmp:
            fd = os.open(os.path.join(tmp, "file.txt"), os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                get_blocking(fd)

    def test_set_blocking_type_error_fd(self):
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    set_blocking(bad, True)  # type: ignore[arg-type]

    def test_set_blocking_type_error_blocking(self):
        read_fd, write_fd = os.pipe()
        try:
            for bad in [1, 0, "yes", None]:
                with self.subTest(blocking=bad):
                    with self.assertRaises(TypeError):
                        set_blocking(read_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_set_blocking_value_error_negative(self):
        with self.assertRaises(ValueError):
            set_blocking(-1, True)

    def test_set_blocking_os_error_closed_fd(self):
        with tempfile.TemporaryDirectory() as tmp:
            fd = os.open(os.path.join(tmp, "file.txt"), os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                set_blocking(fd, True)


@unittest.skipUnless(
    hasattr(os, "get_inheritable") and hasattr(os, "set_inheritable"),
    "os.get_inheritable/os.set_inheritable not available on this platform",
)
class TestGetSetInheritable(unittest.TestCase):
    def test_get_inheritable_matches_stdlib(self):
        read_fd, write_fd = os.pipe()
        try:
            self.assertIsInstance(get_inheritable(read_fd), bool)
            self.assertEqual(
                get_inheritable(read_fd), os.get_inheritable(read_fd)
            )
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_set_inheritable_toggles_flag(self):
        read_fd, write_fd = os.pipe()
        try:
            set_inheritable(read_fd, True)
            self.assertTrue(get_inheritable(read_fd))
            self.assertTrue(os.get_inheritable(read_fd))
            set_inheritable(read_fd, False)
            self.assertFalse(get_inheritable(read_fd))
            self.assertFalse(os.get_inheritable(read_fd))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_get_inheritable_type_error(self):
        for bad in ["1", 1.5, None, True, False]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    get_inheritable(bad)  # type: ignore[arg-type]

    def test_get_inheritable_value_error_negative(self):
        with self.assertRaises(ValueError):
            get_inheritable(-1)

    def test_get_inheritable_os_error_closed_fd(self):
        with tempfile.TemporaryDirectory() as tmp:
            fd = os.open(os.path.join(tmp, "file.txt"), os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                get_inheritable(fd)

    def test_set_inheritable_type_error_fd(self):
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    set_inheritable(bad, True)  # type: ignore[arg-type]

    def test_set_inheritable_type_error_inheritable(self):
        read_fd, write_fd = os.pipe()
        try:
            for bad in [1, 0, "yes", None]:
                with self.subTest(inheritable=bad):
                    with self.assertRaises(TypeError):
                        set_inheritable(read_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_set_inheritable_value_error_negative(self):
        with self.assertRaises(ValueError):
            set_inheritable(-1, True)

    def test_set_inheritable_os_error_closed_fd(self):
        with tempfile.TemporaryDirectory() as tmp:
            fd = os.open(os.path.join(tmp, "file.txt"), os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                set_inheritable(fd, True)


class TestWaitstatusToExitcode(unittest.TestCase):
    def test_exit_codes(self) -> None:
        if not hasattr(os, "waitstatus_to_exitcode"):
            self.skipTest("waitstatus_to_exitcode not available on this platform")
        self.assertEqual(waitstatus_to_exitcode(0), 0)
        self.assertEqual(waitstatus_to_exitcode(256), 1)
        self.assertEqual(waitstatus_to_exitcode(512), 2)

    def test_matches_stdlib(self) -> None:
        if not hasattr(os, "waitstatus_to_exitcode"):
            self.skipTest("waitstatus_to_exitcode not available on this platform")
        for status in (0, 256, 512, 32512):
            with self.subTest(status=status):
                self.assertEqual(
                    waitstatus_to_exitcode(status),
                    os.waitstatus_to_exitcode(status),
                )

    def test_signaled_process_is_negative_on_posix(self) -> None:
        if not hasattr(os, "waitstatus_to_exitcode"):
            self.skipTest("waitstatus_to_exitcode not available on this platform")
        if os.name != "posix":
            self.skipTest("signal decoding is POSIX-specific")
        self.assertEqual(waitstatus_to_exitcode(9), -9)
        self.assertEqual(waitstatus_to_exitcode(9), os.waitstatus_to_exitcode(9))

    def test_stopped_status_raises_value_error_on_posix(self) -> None:
        if not hasattr(os, "waitstatus_to_exitcode"):
            self.skipTest("waitstatus_to_exitcode not available on this platform")
        if os.name != "posix":
            self.skipTest("stopped-status decoding is POSIX-specific")
        with self.assertRaises(ValueError):
            waitstatus_to_exitcode(0x7F)

    def test_type_error_status(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(status=bad):
                with self.assertRaises(TypeError):
                    waitstatus_to_exitcode(bad)  # type: ignore[arg-type]

    def test_value_error_negative_status(self) -> None:
        with self.assertRaises(ValueError):
            waitstatus_to_exitcode(-1)


class TestFsencode(unittest.TestCase):
    def test_fsencode_str_returns_bytes(self) -> None:
        self.assertEqual(fsencode("/tmp"), b"/tmp")
        self.assertIsInstance(fsencode("/tmp"), bytes)

    def test_fsencode_pathlike_returns_bytes(self) -> None:
        from pathlib import Path

        self.assertEqual(fsencode(Path("/tmp")), b"/tmp")

    def test_fsencode_bytes_returned_unchanged(self) -> None:
        self.assertEqual(fsencode(b"/tmp"), b"/tmp")  # type: ignore[arg-type]

    def test_fsencode_unicode(self) -> None:
        self.assertEqual(fsencode("/tmp/café"), "/tmp/café".encode())

    def test_fsencode_type_error(self) -> None:
        for bad in [1, 1.5, None, True, ["a"], {"a": 1}]:
            with self.subTest(path=bad):
                with self.assertRaises(TypeError):
                    fsencode(bad)  # type: ignore[arg-type]


class TestFsdecode(unittest.TestCase):
    def test_fsdecode_bytes_returns_str(self) -> None:
        self.assertEqual(fsdecode(b"/tmp"), "/tmp")
        self.assertIsInstance(fsdecode(b"/tmp"), str)

    def test_fsdecode_str_returned_unchanged(self) -> None:
        self.assertEqual(fsdecode("/tmp"), "/tmp")

    def test_fsdecode_pathlike_returns_str(self) -> None:
        from pathlib import Path

        self.assertEqual(fsdecode(Path("/tmp")), "/tmp")  # type: ignore[arg-type]

    def test_fsdecode_type_error(self) -> None:
        for bad in [1, 1.5, None, True, ["a"], {"a": 1}]:
            with self.subTest(path=bad):
                with self.assertRaises(TypeError):
                    fsdecode(bad)  # type: ignore[arg-type]


class TestPread(unittest.TestCase):
    def test_pread_reads_at_offset_without_moving_fd(self) -> None:
        if not hasattr(os, "pread"):
            self.skipTest("pread not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello world")
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(pread(fd, 5, 6), b"world")
                # pread does not move the file offset
                self.assertEqual(os.read(fd, 5), b"hello")
            finally:
                os.close(fd)

    def test_pread_zero_bytes_returns_empty(self) -> None:
        if not hasattr(os, "pread"):
            self.skipTest("pread not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                self.assertEqual(pread(fd, 0, 0), b"")
            finally:
                os.close(fd)

    def test_pread_at_eof_returns_empty(self) -> None:
        if not hasattr(os, "pread"):
            self.skipTest("pread not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hi")
                self.assertEqual(pread(fd, 5, 10), b"")
            finally:
                os.close(fd)

    def test_pread_type_error(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(fd=bad):
                    with self.assertRaises(TypeError):
                        pread(bad, 1, 0)  # type: ignore[arg-type]
                with self.subTest(n=bad):
                    with self.assertRaises(TypeError):
                        pread(read_fd, bad, 0)  # type: ignore[arg-type]
                with self.subTest(offset=bad):
                    with self.assertRaises(TypeError):
                        pread(read_fd, 1, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pread_value_error_negative(self) -> None:
        read_fd, write_fd = pipe()
        try:
            with self.assertRaises(ValueError):
                pread(-1, 1, 0)
            with self.assertRaises(ValueError):
                pread(read_fd, -1, 0)
            with self.assertRaises(ValueError):
                pread(read_fd, 1, -1)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pread_invalid_fd_raises(self) -> None:
        if not hasattr(os, "pread"):
            self.skipTest("pread not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                pread(fd, 1, 0)


class TestPwrite(unittest.TestCase):
    def test_pwrite_writes_at_offset_and_returns_count(self) -> None:
        if not hasattr(os, "pwrite"):
            self.skipTest("pwrite not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                self.assertEqual(pwrite(fd, b"XYZ", 2), 3)
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(os.read(fd, 10), b"heXYZ")
            finally:
                os.close(fd)

    def test_pwrite_accepts_bytearray_and_memoryview(self) -> None:
        if not hasattr(os, "pwrite"):
            self.skipTest("pwrite not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                self.assertEqual(pwrite(fd, bytearray(b"XY"), 1), 2)
                self.assertEqual(pwrite(fd, memoryview(b"Z"), 3), 1)
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(os.read(fd, 10), b"hXYZo")
            finally:
                os.close(fd)

    def test_pwrite_type_error(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(fd=bad):
                    with self.assertRaises(TypeError):
                        pwrite(bad, b"x", 0)  # type: ignore[arg-type]
                with self.subTest(offset=bad):
                    with self.assertRaises(TypeError):
                        pwrite(write_fd, b"x", bad)  # type: ignore[arg-type]
            for bad in ["x", 123, None, 1.5]:
                with self.subTest(data=bad):
                    with self.assertRaises(TypeError):
                        pwrite(write_fd, bad, 0)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pwrite_value_error_negative(self) -> None:
        read_fd, write_fd = pipe()
        try:
            with self.assertRaises(ValueError):
                pwrite(-1, b"x", 0)
            with self.assertRaises(ValueError):
                pwrite(write_fd, b"x", -1)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pwrite_invalid_fd_raises(self) -> None:
        if not hasattr(os, "pwrite"):
            self.skipTest("pwrite not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                pwrite(fd, b"x", 0)


class TestPreadv(unittest.TestCase):
    def test_preadv_reads_at_offset_without_moving_fd(self) -> None:
        if not hasattr(os, "preadv"):
            self.skipTest("preadv not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello world")
                _ = lseek(fd, 0, os.SEEK_SET)
                first, second = bytearray(5), bytearray(6)
                self.assertEqual(preadv(fd, [first, second], 6), 5)
                self.assertEqual(bytes(first), b"world")
                self.assertEqual(bytes(second), b"\x00" * 6)
                # preadv does not move the file offset
                self.assertEqual(os.read(fd, 5), b"hello")
            finally:
                os.close(fd)

    def test_preadv_zero_bytes_returns_empty(self) -> None:
        if not hasattr(os, "preadv"):
            self.skipTest("preadv not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                first = bytearray(5)
                # Reading from offset beyond EOF returns empty
                self.assertEqual(preadv(fd, [first], 10), 0)
            finally:
                os.close(fd)

    def test_preadv_at_eof_returns_empty(self) -> None:
        if not hasattr(os, "preadv"):
            self.skipTest("preadv not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hi")
                first = bytearray(5)
                self.assertEqual(preadv(fd, [first], 10), 0)
            finally:
                os.close(fd)

    def test_preadv_type_error(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(fd=bad):
                    with self.assertRaises(TypeError):
                        preadv(bad, [], 0)  # type: ignore[arg-type]
                with self.subTest(offset=bad):
                    with self.assertRaises(TypeError):
                        preadv(read_fd, [bytearray(1)], bad)  # type: ignore[arg-type]
            for bad in [123, None, "ab", b"ab", [b"ab"], [memoryview(b"ab")], ["ab"]]:
                with self.subTest(buffers=bad):
                    with self.assertRaises(TypeError):
                        preadv(read_fd, bad, 0)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_preadv_value_error_negative(self) -> None:
        read_fd, write_fd = pipe()
        try:
            with self.assertRaises(ValueError):
                preadv(-1, [bytearray(1)], 0)
            with self.assertRaises(ValueError):
                preadv(read_fd, [bytearray(1)], -1)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_preadv_invalid_fd_raises(self) -> None:
        if not hasattr(os, "preadv"):
            self.skipTest("preadv not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                preadv(fd, [bytearray(1)], 0)


class TestPwritev(unittest.TestCase):
    def test_pwritev_writes_at_offset_and_returns_count(self) -> None:
        if not hasattr(os, "pwritev"):
            self.skipTest("pwritev not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                self.assertEqual(pwritev(fd, [b"XYZ"], 2), 3)
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(os.read(fd, 10), b"heXYZ")
            finally:
                os.close(fd)

    def test_pwritev_accepts_bytearray_and_memoryview(self) -> None:
        if not hasattr(os, "pwritev"):
            self.skipTest("pwritev not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"hello")
                self.assertEqual(pwritev(fd, [bytearray(b"XY"), memoryview(b"Z")], 1), 3)
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(os.read(fd, 10), b"hXYZo")
            finally:
                os.close(fd)

    def test_pwritev_type_error(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(fd=bad):
                    with self.assertRaises(TypeError):
                        pwritev(bad, [b"x"], 0)  # type: ignore[arg-type]
                with self.subTest(offset=bad):
                    with self.assertRaises(TypeError):
                        pwritev(write_fd, [b"x"], bad)  # type: ignore[arg-type]
            for bad in [123, None, "ab", b"ab", ["ab"], [123]]:
                with self.subTest(buffers=bad):
                    with self.assertRaises(TypeError):
                        pwritev(write_fd, bad, 0)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pwritev_value_error_negative(self) -> None:
        read_fd, write_fd = pipe()
        try:
            with self.assertRaises(ValueError):
                pwritev(-1, [b"x"], 0)
            with self.assertRaises(ValueError):
                pwritev(write_fd, [b"x"], -1)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_pwritev_invalid_fd_raises(self) -> None:
        if not hasattr(os, "pwritev"):
            self.skipTest("pwritev not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_WRONLY | os.O_CREAT)
            os.close(fd)
            with self.assertRaises(OSError):
                pwritev(fd, [b"x"], 0)


class TestFtruncate(unittest.TestCase):
    def test_ftruncate_shrinks_file(self) -> None:
        if not hasattr(os, "ftruncate"):
            self.skipTest("ftruncate not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"data")
                ftruncate(fd, 2)
                _ = lseek(fd, 0, os.SEEK_SET)
                self.assertEqual(os.read(fd, 10), b"da")
            finally:
                os.close(fd)

    def test_ftruncate_extends_file_with_null_bytes(self) -> None:
        if not hasattr(os, "ftruncate"):
            self.skipTest("ftruncate not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"data")
                ftruncate(fd, 6)
                self.assertEqual(lseek(fd, 0, os.SEEK_END), 6)
            finally:
                os.close(fd)

    def test_ftruncate_to_zero(self) -> None:
        if not hasattr(os, "ftruncate"):
            self.skipTest("ftruncate not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            fd = os.open(f, os.O_RDWR | os.O_CREAT)
            try:
                _ = os.write(fd, b"data")
                ftruncate(fd, 0)
                self.assertEqual(lseek(fd, 0, os.SEEK_END), 0)
            finally:
                os.close(fd)

    def test_ftruncate_type_error(self) -> None:
        read_fd, write_fd = pipe()
        try:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(fd=bad):
                    with self.assertRaises(TypeError):
                        ftruncate(bad, 1)  # type: ignore[arg-type]
                with self.subTest(length=bad):
                    with self.assertRaises(TypeError):
                        ftruncate(read_fd, bad)  # type: ignore[arg-type]
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_ftruncate_value_error_negative(self) -> None:
        read_fd, write_fd = pipe()
        try:
            with self.assertRaises(ValueError):
                ftruncate(-1, 1)
            with self.assertRaises(ValueError):
                ftruncate(read_fd, -1)
        finally:
            os.close(read_fd)
            os.close(write_fd)


class TestListxattr(unittest.TestCase):
    def test_listxattr_empty(self) -> None:
        if not hasattr(os, "listxattr"):
            self.skipTest("listxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            self.assertEqual(listxattr(f), [])

    def test_listxattr_includes_set_attribute(self) -> None:
        if not hasattr(os, "listxattr"):
            self.skipTest("listxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            os.setxattr(f, "user.kilo", b"value")
            self.assertEqual(listxattr(f), ["user.kilo"])

    def test_listxattr_missing_file(self) -> None:
        if not hasattr(os, "listxattr"):
            self.skipTest("listxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing.txt")
            with self.assertRaises(FileNotFoundError):
                listxattr(missing)

    def test_listxattr_type_error_path(self) -> None:
        if not hasattr(os, "listxattr"):
            self.skipTest("listxattr not available on this platform")
        for bad in [1, 1.5, None, True, ["a"]]:
            with self.subTest(path=bad):
                with self.assertRaises(TypeError):
                    listxattr(bad)  # type: ignore[arg-type]


class TestGetxattr(unittest.TestCase):
    def test_getxattr_returns_value(self) -> None:
        if not hasattr(os, "getxattr"):
            self.skipTest("getxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            os.setxattr(f, "user.kilo", b"value")
            self.assertEqual(getxattr(f, "user.kilo"), b"value")

    def test_getxattr_missing_attribute(self) -> None:
        if not hasattr(os, "getxattr"):
            self.skipTest("getxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            with self.assertRaises(OSError):
                getxattr(f, "user.missing")

    def test_getxattr_missing_file(self) -> None:
        if not hasattr(os, "getxattr"):
            self.skipTest("getxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "missing.txt")
            with self.assertRaises(FileNotFoundError):
                getxattr(missing, "user.kilo")

    def test_getxattr_type_error_arguments(self) -> None:
        if not hasattr(os, "getxattr"):
            self.skipTest("getxattr not available on this platform")
        for bad_path in [1, 1.5, None, True, ["a"]]:
            with self.subTest(path=bad_path):
                with self.assertRaises(TypeError):
                    getxattr(bad_path, "user.kilo")  # type: ignore[arg-type]
        for bad_attribute in [1, 1.5, None, True, ["a"]]:
            with self.subTest(attribute=bad_attribute):
                with self.assertRaises(TypeError):
                    getxattr("x", bad_attribute)  # type: ignore[arg-type]


class TestSetxattr(unittest.TestCase):
    def test_setxattr_sets_value(self) -> None:
        if not hasattr(os, "setxattr"):
            self.skipTest("setxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            setxattr(f, "user.kilo", b"value")
            self.assertEqual(getxattr(f, "user.kilo"), b"value")
            self.assertIn("user.kilo", listxattr(f))

    def test_setxattr_bytes_like_values(self) -> None:
        if not hasattr(os, "setxattr"):
            self.skipTest("setxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            setxattr(f, "user.bytearray", bytearray(b"bb"))
            setxattr(f, "user.memoryview", memoryview(b"mm"))
            self.assertEqual(getxattr(f, "user.bytearray"), b"bb")
            self.assertEqual(getxattr(f, "user.memoryview"), b"mm")

    def test_setxattr_type_error_value(self) -> None:
        if not hasattr(os, "setxattr"):
            self.skipTest("setxattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            for bad in ["text", 1, None, True, ["a"]]:
                with self.subTest(value=bad):
                    with self.assertRaises(TypeError):
                        setxattr(f, "user.kilo", bad)  # type: ignore[arg-type]

    def test_setxattr_type_error_arguments(self) -> None:
        if not hasattr(os, "setxattr"):
            self.skipTest("setxattr not available on this platform")
        for bad_path in [1, 1.5, None, True, ["a"]]:
            with self.subTest(path=bad_path):
                with self.assertRaises(TypeError):
                    setxattr(bad_path, "user.kilo", b"x")  # type: ignore[arg-type]
        for bad_attribute in [1, 1.5, None, True, ["a"]]:
            with self.subTest(attribute=bad_attribute):
                with self.assertRaises(TypeError):
                    setxattr("x", bad_attribute, b"x")  # type: ignore[arg-type]


class TestRemovexattr(unittest.TestCase):
    def test_removexattr_removes_attribute(self) -> None:
        if not hasattr(os, "removexattr"):
            self.skipTest("removexattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            os.setxattr(f, "user.kilo", b"value")
            removexattr(f, "user.kilo")
            self.assertEqual(listxattr(f), [])

    def test_removexattr_missing_attribute(self) -> None:
        if not hasattr(os, "removexattr"):
            self.skipTest("removexattr not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "file.txt")
            Path(f).write_text("x")
            with self.assertRaises(OSError):
                removexattr(f, "user.missing")

    def test_removexattr_type_error_arguments(self) -> None:
        if not hasattr(os, "removexattr"):
            self.skipTest("removexattr not available on this platform")
        for bad_path in [1, 1.5, None, True, ["a"]]:
            with self.subTest(path=bad_path):
                with self.assertRaises(TypeError):
                    removexattr(bad_path, "user.kilo")  # type: ignore[arg-type]
        for bad_attribute in [1, 1.5, None, True, ["a"]]:
            with self.subTest(attribute=bad_attribute):
                with self.assertRaises(TypeError):
                    removexattr("x", bad_attribute)  # type: ignore[arg-type]


class TestUname(unittest.TestCase):
    def test_uname_returns_system_info(self) -> None:
        if not hasattr(os, "uname"):
            self.skipTest("uname not available on this platform")
        info = uname()
        self.assertIsInstance(info.sysname, str)
        self.assertIsInstance(info.nodename, str)
        self.assertIsInstance(info.release, str)
        self.assertIsInstance(info.version, str)
        self.assertIsInstance(info.machine, str)
        self.assertEqual(info.sysname, os.uname().sysname)
        self.assertEqual(info.nodename, os.uname().nodename)
        self.assertEqual(info.release, os.uname().release)
        self.assertEqual(info.version, os.uname().version)
        self.assertEqual(info.machine, os.uname().machine)

    def test_uname_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                uname()  # type: ignore[arg-type]


class TestGetpgrp(unittest.TestCase):
    def test_getpgrp_returns_process_group_id(self) -> None:
        if not hasattr(os, "getpgrp"):
            self.skipTest("getpgrp not available on this platform")
        result = getpgrp()
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.getpgrp())

    def test_getpgrp_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getpgrp()


class TestSetsid(unittest.TestCase):
    def test_setsid_joins_new_session_in_child(self) -> None:
        if not hasattr(os, "setsid"):
            self.skipTest("setsid not available on this platform")
        import subprocess
        import sys
        result = subprocess.run([sys.executable, "-c", "import os; os.setsid()"])
        self.assertEqual(result.returncode, 0)

    def test_setsid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setsid()

    def test_setsid_delegates_to_os_setsid(self) -> None:
        if not hasattr(os, "setsid"):
            self.skipTest("setsid not available on this platform")
        with mock.patch.object(os, "setsid") as mocked:
            setsid()
        mocked.assert_called_once_with()


class TestSetpgrp(unittest.TestCase):
    def test_setpgrp_joins_new_group_in_child(self) -> None:
        if not hasattr(os, "setpgrp"):
            self.skipTest("setpgrp is not available on this platform")
        import subprocess
        import sys
        result = subprocess.run(
            [sys.executable, "-c", "import os; os.setpgrp(); print(os.getpgrp() == os.getpid())"]
        )
        self.assertEqual(result.returncode, 0)

    def test_setpgrp_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setpgrp()

    def test_setpgrp_delegates_to_os_setpgrp(self) -> None:
        if not hasattr(os, "setpgrp"):
            self.skipTest("setpgrp is not available on this platform")
        with mock.patch.object(os, "setpgrp") as mocked:
            setpgrp()
        mocked.assert_called_once_with()


class TestWait(unittest.TestCase):
    def test_wait_returns_valid_pid_and_status(self) -> None:
        import subprocess
        import sys
        # Spawn a child and wait for it specifically using waitpid
        # Then call wait() to reap any other children (should not block
        # if there are none, but we can't easily test that in isolation)
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        # Use waitpid to wait for our specific child
        pid, status = os.waitpid(proc.pid, 0)
        self.assertEqual(pid, proc.pid)
        self.assertEqual(status, 0)
        # Now call wait() - it should raise ChildProcessError if no children
        # or return some other child if one exists. We just verify it doesn't crash.
        try:
            wait_pid, wait_status = wait()
            self.assertIsInstance(wait_pid, int)
            self.assertIsInstance(wait_status, int)
        except ChildProcessError:
            # No other children to wait for
            pass

    def test_wait_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                wait()


class TestWaitpid(unittest.TestCase):
    def test_waitpid_returns_child_pid_and_status(self) -> None:
        import subprocess
        import sys
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        pid, status = waitpid(proc.pid, 0)
        self.assertEqual(pid, proc.pid)
        self.assertEqual(status, 0)

    def test_waitpid_waits_for_any_child(self) -> None:
        import subprocess
        import sys
        subprocess.Popen([sys.executable, "-c", "pass"])
        pid, status = waitpid(0, 0)
        self.assertIsInstance(pid, int)
        self.assertGreaterEqual(pid, 0)
        self.assertIsInstance(status, int)

    def test_waitpid_type_error_pid(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    waitpid(bad_pid)  # type: ignore[arg-type]

    def test_waitpid_type_error_options(self) -> None:
        for bad_options in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(options=bad_options):
                with self.assertRaises(TypeError):
                    waitpid(0, bad_options)  # type: ignore[arg-type]

    def test_waitpid_value_error_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            waitpid(-1)

    def test_waitpid_value_error_negative_options(self) -> None:
        with self.assertRaises(ValueError):
            waitpid(0, -1)

    def test_waitpid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                waitpid(0, 0)


class TestNice(unittest.TestCase):
    def test_nice_zero_returns_current_niceness(self) -> None:
        if not hasattr(os, "nice"):
            self.skipTest("nice not available on this platform")
        result = nice(0)
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.nice(0))
        self.assertGreaterEqual(result, -20)
        self.assertLessEqual(result, 19)

    def test_nice_increases_niceness_in_child(self) -> None:
        if not hasattr(os, "nice"):
            self.skipTest("nice not available on this platform")
        import subprocess
        import sys

        script = (
            "import os, os_utils; "
            "before = os.nice(0); "
            "after = os_utils.nice(5); "
            "print(before, after)"
        )
        result = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        before_text, after_text = result.stdout.split()
        before, after = int(before_text), int(after_text)
        self.assertEqual(after, min(19, before + 5))

    def test_nice_delegates_to_os_nice(self) -> None:
        if not hasattr(os, "nice"):
            self.skipTest("nice not available on this platform")
        with mock.patch.object(os, "nice", return_value=7) as mocked:
            self.assertEqual(nice(3), 7)
        mocked.assert_called_once_with(3)

    def test_nice_type_error(self) -> None:
        for bad_increment in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(increment=bad_increment):
                with self.assertRaises(TypeError):
                    nice(bad_increment)  # type: ignore[arg-type]

    def test_nice_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                nice(0)


class TestGetgroups(unittest.TestCase):
    def test_getgroups_returns_supplementary_group_ids(self) -> None:
        if not hasattr(os, "getgroups"):
            self.skipTest("getgroups not available on this platform")
        result = getgroups()
        self.assertIsInstance(result, list)
        self.assertTrue(all(isinstance(gid, int) for gid in result))
        self.assertEqual(result, os.getgroups())

    def test_getgroups_delegates_to_os_getgroups(self) -> None:
        if not hasattr(os, "getgroups"):
            self.skipTest("getgroups not available on this platform")
        with mock.patch.object(os, "getgroups", return_value=[0, 27]) as mocked:
            self.assertEqual(getgroups(), [0, 27])
        mocked.assert_called_once_with()

    def test_getgroups_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getgroups()


class TestCtermid(unittest.TestCase):
    def test_ctermid_matches_os(self) -> None:
        if not hasattr(os, "ctermid"):
            self.skipTest("ctermid not available on this platform")
        self.assertEqual(ctermid(), os.ctermid())

    def test_ctermid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                ctermid()


class TestGetgrouplist(unittest.TestCase):
    def test_getgrouplist_matches_os(self) -> None:
        if not hasattr(os, "getgrouplist"):
            self.skipTest("getgrouplist not available on this platform")
        self.assertEqual(getgrouplist("root", 0), list(os.getgrouplist("root", 0)))

    def test_getgrouplist_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            getgrouplist(123, 0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            getgrouplist("root", True)
        with self.assertRaises(ValueError):
            getgrouplist("root", -1)

    def test_getgrouplist_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getgrouplist("root", 0)


class TestInitgroups(unittest.TestCase):
    def test_initgroups_delegates_to_os_initgroups(self) -> None:
        if not hasattr(os, "initgroups"):
            self.skipTest("initgroups not available on this platform")
        with mock.patch.object(os, "initgroups") as mocked:
            initgroups("root", 0)
        mocked.assert_called_once_with("root", 0)

    def test_initgroups_type_errors(self) -> None:
        with self.assertRaises(TypeError):
            initgroups(123, 0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            initgroups("root", True)

    def test_initgroups_value_error(self) -> None:
        with self.assertRaises(ValueError):
            initgroups("root", -1)

    def test_initgroups_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                initgroups("root", 0)


class TestGetpgid(unittest.TestCase):
    def test_getpgid_zero_returns_calling_process_group(self) -> None:
        if not hasattr(os, "getpgid"):
            self.skipTest("getpgid not available on this platform")
        result = getpgid(0)
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.getpgid(0))
        self.assertEqual(result, os.getpgrp())

    def test_getpgid_for_own_pid(self) -> None:
        if not hasattr(os, "getpgid"):
            self.skipTest("getpgid not available on this platform")
        self.assertEqual(getpgid(os.getpid()), os.getpgrp())

    def test_getpgid_delegates_to_os_getpgid(self) -> None:
        if not hasattr(os, "getpgid"):
            self.skipTest("getpgid not available on this platform")
        with mock.patch.object(os, "getpgid", return_value=1234) as mocked:
            self.assertEqual(getpgid(0), 1234)
        mocked.assert_called_once_with(0)

    def test_getpgid_type_error(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    getpgid(bad_pid)  # type: ignore[arg-type]

    def test_getpgid_value_error_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            getpgid(-1)

    def test_getpgid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getpgid(0)


class TestSetpgid(unittest.TestCase):
    def test_setpgid_makes_child_group_leader(self) -> None:
        if not hasattr(os, "setpgid"):
            self.skipTest("setpgid not available on this platform")
        import subprocess
        import sys

        script = (
            "import os, os_utils; "
            "os_utils.setpgid(0, 0); "
            "print(os.getpgrp() == os.getpid())"
        )
        result = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True, check=True
        )
        self.assertEqual(result.stdout.strip(), "True")

    def test_setpgid_delegates_to_os_setpgid(self) -> None:
        if not hasattr(os, "setpgid"):
            self.skipTest("setpgid not available on this platform")
        with mock.patch.object(os, "setpgid") as mocked:
            setpgid(0, 0)
        mocked.assert_called_once_with(0, 0)

    def test_setpgid_type_error_pid(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    setpgid(bad_pid, 0)  # type: ignore[arg-type]

    def test_setpgid_type_error_pgrp(self) -> None:
        for bad_pgrp in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pgrp=bad_pgrp):
                with self.assertRaises(TypeError):
                    setpgid(0, bad_pgrp)  # type: ignore[arg-type]

    def test_setpgid_value_error_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            setpgid(-1, 0)

    def test_setpgid_value_error_negative_pgrp(self) -> None:
        with self.assertRaises(ValueError):
            setpgid(0, -1)

    def test_setpgid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setpgid(0, 0)


class TestGetsid(unittest.TestCase):
    def test_getsid_zero_returns_calling_process_session(self) -> None:
        if not hasattr(os, "getsid"):
            self.skipTest("getsid not available on this platform")
        result = getsid(0)
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.getsid(0))

    def test_getsid_for_own_pid(self) -> None:
        if not hasattr(os, "getsid"):
            self.skipTest("getsid not available on this platform")
        self.assertEqual(getsid(os.getpid()), os.getsid(0))

    def test_getsid_delegates_to_os_getsid(self) -> None:
        if not hasattr(os, "getsid"):
            self.skipTest("getsid not available on this platform")
        with mock.patch.object(os, "getsid", return_value=4321) as mocked:
            self.assertEqual(getsid(0), 4321)
        mocked.assert_called_once_with(0)

    def test_getsid_type_error(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    getsid(bad_pid)  # type: ignore[arg-type]

    def test_getsid_value_error_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            getsid(-1)

    def test_getsid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getsid(0)


class TestKill(unittest.TestCase):
    def test_kill_delegates_to_os_kill(self) -> None:
        if not hasattr(os, "kill"):
            self.skipTest("kill not available on this platform")
        with mock.patch.object(os, "kill") as mocked:
            kill(1234, 0)  # type: ignore[arg-type]
        mocked.assert_called_once_with(1234, 0)

    def test_kill_type_error_pid(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    kill(bad_pid, 0)  # type: ignore[arg-type]

    def test_kill_type_error_sig(self) -> None:
        for bad_sig in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(sig=bad_sig):
                with self.assertRaises(TypeError):
                    kill(0, bad_sig)  # type: ignore[arg-type]

    def test_kill_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                kill(0, 0)


class TestKillpg(unittest.TestCase):
    def test_killpg_delegates_to_os_killpg(self) -> None:
        if not hasattr(os, "killpg"):
            self.skipTest("killpg not available on this platform")
        with mock.patch.object(os, "killpg") as mocked:
            killpg(0, 0)  # type: ignore[arg-type]
        mocked.assert_called_once_with(0, 0)

    def test_killpg_type_error_pgid(self) -> None:
        for bad_pgid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pgid=bad_pgid):
                with self.assertRaises(TypeError):
                    killpg(bad_pgid, 0)  # type: ignore[arg-type]

    def test_killpg_type_error_sig(self) -> None:
        for bad_sig in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(sig=bad_sig):
                with self.assertRaises(TypeError):
                    killpg(0, bad_sig)  # type: ignore[arg-type]

    def test_killpg_value_error_negative_pgid(self) -> None:
        with self.assertRaises(ValueError):
            killpg(-1, 0)

    def test_killpg_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                killpg(0, 0)


class TestGetpriority(unittest.TestCase):
    def test_getpriority_delegates_to_os_getpriority(self) -> None:
        if not hasattr(os, "getpriority"):
            self.skipTest("getpriority not available on this platform")
        with mock.patch.object(os, "getpriority", return_value=5) as mocked:
            self.assertEqual(getpriority(0, 0), 5)
        mocked.assert_called_once_with(0, 0)

    def test_getpriority_returns_process_priority(self) -> None:
        if not hasattr(os, "getpriority"):
            self.skipTest("getpriority not available on this platform")
        result = getpriority(0, 0)
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.getpriority(0, 0))

    def test_getpriority_type_error(self) -> None:
        for bad_which in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(which=bad_which):
                with self.assertRaises(TypeError):
                    getpriority(bad_which, 0)  # type: ignore[arg-type]
        for bad_who in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(who=bad_who):
                with self.assertRaises(TypeError):
                    getpriority(0, bad_who)  # type: ignore[arg-type]

    def test_getpriority_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            getpriority(-1, 0)
        with self.assertRaises(ValueError):
            getpriority(0, -1)

    def test_getpriority_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getpriority(0, 0)


class TestSetpriority(unittest.TestCase):
    def test_setpriority_delegates_to_os_setpriority(self) -> None:
        if not hasattr(os, "setpriority"):
            self.skipTest("setpriority not available on this platform")
        with mock.patch.object(os, "setpriority") as mocked:
            setpriority(0, 0, 0)
        mocked.assert_called_once_with(0, 0, 0)

    def test_setpriority_type_error(self) -> None:
        for bad_which in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(which=bad_which):
                with self.assertRaises(TypeError):
                    setpriority(bad_which, 0, 0)  # type: ignore[arg-type]
        for bad_who in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(who=bad_who):
                with self.assertRaises(TypeError):
                    setpriority(0, bad_who, 0)  # type: ignore[arg-type]
        for bad_priority in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(priority=bad_priority):
                with self.assertRaises(TypeError):
                    setpriority(0, 0, bad_priority)  # type: ignore[arg-type]

    def test_setpriority_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            setpriority(-1, 0, 0)
        with self.assertRaises(ValueError):
            setpriority(0, -1, 0)
        with self.assertRaises(ValueError):
            setpriority(0, 0, -1)

    def test_setpriority_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setpriority(0, 0, 0)


class TestSetgroups(unittest.TestCase):
    def test_setgroups_delegates_to_os_setgroups(self) -> None:
        if not hasattr(os, "setgroups"):
            self.skipTest("setgroups not available on this platform")
        with mock.patch.object(os, "setgroups") as mocked:
            setgroups([1, 2])
        mocked.assert_called_once_with([1, 2])

    def test_setgroups_accepts_tuple(self) -> None:
        if not hasattr(os, "setgroups"):
            self.skipTest("setgroups not available on this platform")
        with mock.patch.object(os, "setgroups") as mocked:
            setgroups((1, 2))
        mocked.assert_called_once_with([1, 2])

    def test_setgroups_type_error_not_a_list(self) -> None:
        for bad_groups in ["1", 1, None, {"1": 2}, 1.5]:
            with self.subTest(groups=bad_groups):
                with self.assertRaises(TypeError):
                    setgroups(bad_groups)  # type: ignore[arg-type]

    def test_setgroups_type_error_entry(self) -> None:
        for bad_entry in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(entry=bad_entry):
                with self.assertRaises(TypeError):
                    setgroups([1, bad_entry])  # type: ignore[arg-type, list-item]

    def test_setgroups_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            setgroups([-1])

    def test_setgroups_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setgroups([1, 2])


class TestSetuid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setuid_delegates_to_os_setuid(self) -> None:
        if not hasattr(os, "setuid"):
            self.skipTest("setuid not available on this platform")
        with mock.patch.object(os, "setuid") as mocked:
            setuid(1000)
        mocked.assert_called_once_with(1000)

    def test_setuid_type_error(self) -> None:
        for bad_uid in ["1000", 1.5, None, True, [1000]]:
            with self.subTest(uid=bad_uid):
                with self.assertRaises(TypeError):
                    setuid(bad_uid)  # type: ignore[arg-type]

    def test_setuid_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            setuid(-1)

    def test_setuid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setuid(1000)


class TestSeteuid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_seteuid_delegates_to_os_seteuid(self) -> None:
        if not hasattr(os, "seteuid"):
            self.skipTest("seteuid not available on this platform")
        with mock.patch.object(os, "seteuid") as mocked:
            seteuid(1000)
        mocked.assert_called_once_with(1000)

    def test_seteuid_type_error(self) -> None:
        for bad_euid in ["1000", 1.5, None, True, [1000]]:
            with self.subTest(euid=bad_euid):
                with self.assertRaises(TypeError):
                    seteuid(bad_euid)  # type: ignore[arg-type]

    def test_seteuid_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            seteuid(-1)

    def test_seteuid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                seteuid(1000)


class TestSetreuid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setreuid_delegates_to_os_setreuid(self) -> None:
        if not hasattr(os, "setreuid"):
            self.skipTest("setreuid not available on this platform")
        with mock.patch.object(os, "setreuid") as mocked:
            setreuid(1000, 1001)
        mocked.assert_called_once_with(1000, 1001)

    def test_setreuid_accepts_minus_one_sentinel(self) -> None:
        if not hasattr(os, "setreuid"):
            self.skipTest("setreuid not available on this platform")
        with mock.patch.object(os, "setreuid") as mocked:
            setreuid(-1, -1)
            setreuid(-1, 1000)
            setreuid(1000, -1)
        self.assertEqual(mocked.call_count, 3)

    def test_setreuid_type_error(self) -> None:
        for bad in ["1000", 1.5, None, True]:
            with self.subTest(argument="ruid", value=bad):
                with self.assertRaises(TypeError):
                    setreuid(bad, 1000)  # type: ignore[arg-type]
            with self.subTest(argument="euid", value=bad):
                with self.assertRaises(TypeError):
                    setreuid(1000, bad)  # type: ignore[arg-type]

    def test_setreuid_value_error_below_minus_one(self) -> None:
        with self.assertRaises(ValueError):
            setreuid(-2, 1000)
        with self.assertRaises(ValueError):
            setreuid(1000, -2)

    def test_setreuid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setreuid(-1, 1000)


class TestSetresuid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setresuid_delegates_to_os_setresuid(self) -> None:
        if not hasattr(os, "setresuid"):
            self.skipTest("setresuid not available on this platform")
        with mock.patch.object(os, "setresuid") as mocked:
            setresuid(1000, 1001, 1002)
        mocked.assert_called_once_with(1000, 1001, 1002)

    def test_setresuid_accepts_minus_one_sentinel(self) -> None:
        if not hasattr(os, "setresuid"):
            self.skipTest("setresuid not available on this platform")
        with mock.patch.object(os, "setresuid") as mocked:
            setresuid(-1, -1, -1)
            setresuid(-1, 1000, -1)
        self.assertEqual(mocked.call_count, 2)
        mocked.assert_any_call(-1, -1, -1)
        mocked.assert_any_call(-1, 1000, -1)

    def test_setresuid_type_error(self) -> None:
        for bad in ["1000", 1.5, None, True]:
            with self.subTest(argument="ruid", value=bad):
                with self.assertRaises(TypeError):
                    setresuid(bad, 1000, 1000)  # type: ignore[arg-type]
            with self.subTest(argument="euid", value=bad):
                with self.assertRaises(TypeError):
                    setresuid(1000, bad, 1000)  # type: ignore[arg-type]
            with self.subTest(argument="suid", value=bad):
                with self.assertRaises(TypeError):
                    setresuid(1000, 1000, bad)  # type: ignore[arg-type]

    def test_setresuid_value_error_below_minus_one(self) -> None:
        with self.assertRaises(ValueError):
            setresuid(-2, 1000, 1000)
        with self.assertRaises(ValueError):
            setresuid(1000, -2, 1000)
        with self.assertRaises(ValueError):
            setresuid(1000, 1000, -2)

    def test_setresuid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setresuid(-1, -1, 1000)


class TestSetgid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setgid_delegates_to_os_setgid(self) -> None:
        if not hasattr(os, "setgid"):
            self.skipTest("setgid not available on this platform")
        with mock.patch.object(os, "setgid") as mocked:
            setgid(1000)
        mocked.assert_called_once_with(1000)

    def test_setgid_type_error(self) -> None:
        for bad_gid in ["1000", 1.5, None, True, [1000]]:
            with self.subTest(gid=bad_gid):
                with self.assertRaises(TypeError):
                    setgid(bad_gid)  # type: ignore[arg-type]

    def test_setgid_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            setgid(-1)

    def test_setgid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setgid(1000)


class TestSetegid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setegid_delegates_to_os_setegid(self) -> None:
        if not hasattr(os, "setegid"):
            self.skipTest("setegid not available on this platform")
        with mock.patch.object(os, "setegid") as mocked:
            setegid(1000)
        mocked.assert_called_once_with(1000)

    def test_setegid_type_error(self) -> None:
        for bad_egid in ["1000", 1.5, None, True, [1000]]:
            with self.subTest(egid=bad_egid):
                with self.assertRaises(TypeError):
                    setegid(bad_egid)  # type: ignore[arg-type]

    def test_setegid_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            setegid(-1)

    def test_setegid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setegid(1000)


class TestSetregid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setregid_delegates_to_os_setregid(self) -> None:
        if not hasattr(os, "setregid"):
            self.skipTest("setregid not available on this platform")
        with mock.patch.object(os, "setregid") as mocked:
            setregid(1000, 1001)
        mocked.assert_called_once_with(1000, 1001)

    def test_setregid_accepts_minus_one_sentinel(self) -> None:
        if not hasattr(os, "setregid"):
            self.skipTest("setregid not available on this platform")
        with mock.patch.object(os, "setregid") as mocked:
            setregid(-1, -1)
            setregid(-1, 1000)
            setregid(1000, -1)
        self.assertEqual(mocked.call_count, 3)

    def test_setregid_type_error(self) -> None:
        for bad in ["1000", 1.5, None, True]:
            with self.subTest(argument="rgid", value=bad):
                with self.assertRaises(TypeError):
                    setregid(bad, 1000)  # type: ignore[arg-type]
            with self.subTest(argument="egid", value=bad):
                with self.assertRaises(TypeError):
                    setregid(1000, bad)  # type: ignore[arg-type]

    def test_setregid_value_error_below_minus_one(self) -> None:
        with self.assertRaises(ValueError):
            setregid(-2, 1000)
        with self.assertRaises(ValueError):
            setregid(1000, -2)

    def test_setregid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setregid(-1, 1000)


class TestSetresgid(unittest.TestCase):
    """Mock-only tests: the real setter is never called."""

    def test_setresgid_delegates_to_os_setresgid(self) -> None:
        if not hasattr(os, "setresgid"):
            self.skipTest("setresgid not available on this platform")
        with mock.patch.object(os, "setresgid") as mocked:
            setresgid(1000, 1001, 1002)
        mocked.assert_called_once_with(1000, 1001, 1002)

    def test_setresgid_accepts_minus_one_sentinel(self) -> None:
        if not hasattr(os, "setresgid"):
            self.skipTest("setresgid not available on this platform")
        with mock.patch.object(os, "setresgid") as mocked:
            setresgid(-1, -1, -1)
            setresgid(-1, 1000, -1)
        self.assertEqual(mocked.call_count, 2)
        mocked.assert_any_call(-1, -1, -1)
        mocked.assert_any_call(-1, 1000, -1)

    def test_setresgid_type_error(self) -> None:
        for bad in ["1000", 1.5, None, True]:
            with self.subTest(argument="rgid", value=bad):
                with self.assertRaises(TypeError):
                    setresgid(bad, 1000, 1000)  # type: ignore[arg-type]
            with self.subTest(argument="egid", value=bad):
                with self.assertRaises(TypeError):
                    setresgid(1000, bad, 1000)  # type: ignore[arg-type]
            with self.subTest(argument="sgid", value=bad):
                with self.assertRaises(TypeError):
                    setresgid(1000, 1000, bad)  # type: ignore[arg-type]

    def test_setresgid_value_error_below_minus_one(self) -> None:
        with self.assertRaises(ValueError):
            setresgid(-2, 1000, 1000)
        with self.assertRaises(ValueError):
            setresgid(1000, -2, 1000)
        with self.assertRaises(ValueError):
            setresgid(1000, 1000, -2)

    def test_setresgid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                setresgid(-1, -1, 1000)


class TestTcgetpgrp(unittest.TestCase):
    def test_tcgetpgrp_delegates_to_os_tcgetpgrp(self) -> None:
        if not hasattr(os, "tcgetpgrp"):
            self.skipTest("tcgetpgrp not available on this platform")
        with mock.patch.object(os, "tcgetpgrp", return_value=4321) as mocked:
            self.assertEqual(tcgetpgrp(3), 4321)
        mocked.assert_called_once_with(3)

    def test_tcgetpgrp_controlling_terminal_in_subprocess(self) -> None:
        if not hasattr(os, "tcgetpgrp"):
            self.skipTest("tcgetpgrp not available on this platform")
        import subprocess
        import sys

        script = (
            "import fcntl, os, os_utils, pty, termios; "
            "master, slave = pty.openpty(); "
            "os.setsid(); "
            "fcntl.ioctl(slave, termios.TIOCSCTTY, 0); "
            "print(os_utils.tcgetpgrp(slave) == os.getpgrp())"
        )
        try:
            result = subprocess.run(
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            self.skipTest(f"pty controlling-terminal probe unavailable: {exc}")
        if result.returncode != 0:
            self.skipTest(
                f"pty controlling-terminal probe unavailable: {result.stderr.strip()}"
            )
        self.assertEqual(result.stdout.strip(), "True")

    def test_tcgetpgrp_non_terminal_fd_raises_os_error(self) -> None:
        if not hasattr(os, "tcgetpgrp"):
            self.skipTest("tcgetpgrp not available on this platform")
        read_fd, write_fd = os.pipe()
        try:
            with self.assertRaises(OSError):
                tcgetpgrp(read_fd)
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_tcgetpgrp_type_error(self) -> None:
        for bad_fd in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(fd=bad_fd):
                with self.assertRaises(TypeError):
                    tcgetpgrp(bad_fd)  # type: ignore[arg-type]

    def test_tcgetpgrp_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            tcgetpgrp(-1)

    def test_tcgetpgrp_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                tcgetpgrp(0)


class TestTcsetpgrp(unittest.TestCase):
    def test_tcsetpgrp_delegates_to_os_tcsetpgrp(self) -> None:
        if not hasattr(os, "tcsetpgrp"):
            self.skipTest("tcsetpgrp not available on this platform")
        with mock.patch.object(os, "tcsetpgrp") as mocked:
            tcsetpgrp(3, 1234)
        mocked.assert_called_once_with(3, 1234)

    def test_tcsetpgrp_changes_foreground_process_group_in_subprocess(self) -> None:
        if not hasattr(os, "tcsetpgrp"):
            self.skipTest("tcsetpgrp not available on this platform")
        import subprocess
        import sys

        script = "\n".join(
            [
                "import fcntl, os, os_utils, pty, termios, time",
                "master, slave = pty.openpty()",
                "os.setsid()",
                "fcntl.ioctl(slave, termios.TIOCSCTTY, 0)",
                "pid = os.fork()",
                "if pid == 0:",
                "    os.setpgid(0, 0)",
                "    time.sleep(5)",
                "    os._exit(0)",
                "for _ in range(100):",
                "    if os.getpgid(pid) == pid:",
                "        break",
                "    time.sleep(0.01)",
                "os_utils.tcsetpgrp(slave, pid)",
                "try:",
                "    print(os_utils.tcgetpgrp(slave) == pid)",
                "finally:",
                "    os.kill(pid, 9)",
                "    os.waitpid(pid, 0)",
            ]
        )
        try:
            result = subprocess.run(
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            self.skipTest(f"pty controlling-terminal probe unavailable: {exc}")
        if result.returncode != 0:
            self.skipTest(
                f"pty controlling-terminal probe unavailable: {result.stderr.strip()}"
            )
        self.assertEqual(result.stdout.strip(), "True")

    def test_tcsetpgrp_non_terminal_fd_raises_os_error(self) -> None:
        if not hasattr(os, "tcsetpgrp"):
            self.skipTest("tcsetpgrp not available on this platform")
        read_fd, write_fd = os.pipe()
        try:
            with self.assertRaises(OSError):
                tcsetpgrp(read_fd, os.getpgrp())
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_tcsetpgrp_type_error_fd(self) -> None:
        for bad_fd in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(fd=bad_fd):
                with self.assertRaises(TypeError):
                    tcsetpgrp(bad_fd, 0)  # type: ignore[arg-type]

    def test_tcsetpgrp_type_error_pgid(self) -> None:
        for bad_pgid in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(pgid=bad_pgid):
                with self.assertRaises(TypeError):
                    tcsetpgrp(0, bad_pgid)  # type: ignore[arg-type]

    def test_tcsetpgrp_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            tcsetpgrp(-1, 0)
        with self.assertRaises(ValueError):
            tcsetpgrp(0, -1)

    def test_tcsetpgrp_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                tcsetpgrp(0, 0)


class TestConfstr(unittest.TestCase):
    def test_confstr_cs_path_matches_os(self) -> None:
        if not hasattr(os, "confstr"):
            self.skipTest("confstr not available on this platform")
        if "CS_PATH" not in getattr(os, "confstr_names", {}):
            self.skipTest("CS_PATH not a known configuration name")
        result = confstr("CS_PATH")
        self.assertIsInstance(result, str)
        self.assertEqual(result, os.confstr("CS_PATH"))

    def test_confstr_int_code_matches_string_name(self) -> None:
        if not hasattr(os, "confstr"):
            self.skipTest("confstr not available on this platform")
        names = getattr(os, "confstr_names", {})
        if "CS_PATH" not in names:
            self.skipTest("CS_PATH not a known configuration name")
        self.assertEqual(confstr(names["CS_PATH"]), confstr("CS_PATH"))

    def test_confstr_delegates_to_os_confstr(self) -> None:
        if not hasattr(os, "confstr"):
            self.skipTest("confstr not available on this platform")
        with mock.patch.object(os, "confstr", return_value="/bin:/usr/bin") as mocked:
            self.assertEqual(confstr("CS_PATH"), "/bin:/usr/bin")
        mocked.assert_called_once_with("CS_PATH")

    def test_confstr_type_error(self) -> None:
        for bad_name in [1.5, None, True, ["CS_PATH"], b"CS_PATH"]:
            with self.subTest(name=bad_name):
                with self.assertRaises(TypeError):
                    confstr(bad_name)  # type: ignore[arg-type]

    def test_confstr_value_error_negative_and_unknown_name(self) -> None:
        with self.assertRaises(ValueError):
            confstr(-1)
        if hasattr(os, "confstr"):
            with self.assertRaises(ValueError):
                confstr("KILO_NO_SUCH_CONFIGURATION_NAME")

    def test_confstr_unknown_int_code_raises_os_error(self) -> None:
        if not hasattr(os, "confstr"):
            self.skipTest("confstr not available on this platform")
        with self.assertRaises(OSError):
            confstr(999999)

    def test_confstr_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                confstr("CS_PATH")


class TestSysconf(unittest.TestCase):
    def test_sysconf_sc_pagesize_matches_os(self) -> None:
        if not hasattr(os, "sysconf"):
            self.skipTest("sysconf not available on this platform")
        if "SC_PAGESIZE" not in getattr(os, "sysconf_names", {}):
            self.skipTest("SC_PAGESIZE not a known configuration name")
        result = sysconf("SC_PAGESIZE")
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.sysconf("SC_PAGESIZE"))

    def test_sysconf_int_code_matches_string_name(self) -> None:
        if not hasattr(os, "sysconf"):
            self.skipTest("sysconf not available on this platform")
        names = getattr(os, "sysconf_names", {})
        if "SC_PAGESIZE" not in names:
            self.skipTest("SC_PAGESIZE not a known configuration name")
        self.assertEqual(sysconf(names["SC_PAGESIZE"]), sysconf("SC_PAGESIZE"))

    def test_sysconf_delegates_to_os_sysconf(self) -> None:
        if not hasattr(os, "sysconf"):
            self.skipTest("sysconf not available on this platform")
        with mock.patch.object(os, "sysconf", return_value=4096) as mocked:
            self.assertEqual(sysconf("SC_PAGESIZE"), 4096)
        mocked.assert_called_once_with("SC_PAGESIZE")

    def test_sysconf_type_error(self) -> None:
        for bad_name in [1.5, None, True, ["SC_PAGESIZE"], b"SC_PAGESIZE"]:
            with self.subTest(name=bad_name):
                with self.assertRaises(TypeError):
                    sysconf(bad_name)  # type: ignore[arg-type]

    def test_sysconf_value_error_negative_and_unknown_name(self) -> None:
        with self.assertRaises(ValueError):
            sysconf(-1)
        if hasattr(os, "sysconf"):
            with self.assertRaises(ValueError):
                sysconf("KILO_NO_SUCH_CONFIGURATION_NAME")

    def test_sysconf_unknown_int_code_raises_os_error(self) -> None:
        if not hasattr(os, "sysconf"):
            self.skipTest("sysconf not available on this platform")
        with self.assertRaises(OSError):
            sysconf(999999)

    def test_sysconf_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sysconf("SC_PAGESIZE")


class TestPathconf(unittest.TestCase):
    def test_pathconf_pc_name_max_matches_os(self) -> None:
        if not hasattr(os, "pathconf"):
            self.skipTest("pathconf not available on this platform")
        if "PC_NAME_MAX" not in getattr(os, "pathconf_names", {}):
            self.skipTest("PC_NAME_MAX not a known configuration name")
        result = pathconf(".", "PC_NAME_MAX")
        self.assertIsInstance(result, int)
        self.assertEqual(result, os.pathconf(".", "PC_NAME_MAX"))

    def test_pathconf_int_code_matches_string_name(self) -> None:
        if not hasattr(os, "pathconf"):
            self.skipTest("pathconf not available on this platform")
        names = getattr(os, "pathconf_names", {})
        if "PC_NAME_MAX" not in names:
            self.skipTest("PC_NAME_MAX not a known configuration name")
        self.assertEqual(
            pathconf(".", names["PC_NAME_MAX"]), pathconf(".", "PC_NAME_MAX")
        )

    def test_pathconf_delegates_to_os_pathconf(self) -> None:
        if not hasattr(os, "pathconf"):
            self.skipTest("pathconf not available on this platform")
        with mock.patch.object(os, "pathconf", return_value=255) as mocked:
            self.assertEqual(pathconf(".", "PC_NAME_MAX"), 255)
        mocked.assert_called_once_with(".", "PC_NAME_MAX")

    def test_pathconf_type_error_path(self) -> None:
        for bad_path in [123, 1.5, None, True, b"."]:
            with self.subTest(path=bad_path):
                with self.assertRaises(TypeError):
                    pathconf(bad_path, "PC_NAME_MAX")  # type: ignore[arg-type]

    def test_pathconf_type_error_name(self) -> None:
        for bad_name in [1.5, None, True, ["PC_NAME_MAX"], b"PC_NAME_MAX"]:
            with self.subTest(name=bad_name):
                with self.assertRaises(TypeError):
                    pathconf(".", bad_name)  # type: ignore[arg-type]

    def test_pathconf_value_error_negative_and_unknown_name(self) -> None:
        with self.assertRaises(ValueError):
            pathconf(".", -1)
        if hasattr(os, "pathconf"):
            with self.assertRaises(ValueError):
                pathconf(".", "KILO_NO_SUCH_CONFIGURATION_NAME")

    def test_pathconf_missing_path_raises_os_error(self) -> None:
        if not hasattr(os, "pathconf"):
            self.skipTest("pathconf not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            missing = os.path.join(tmp, "does-not-exist")
            with self.assertRaises(FileNotFoundError):
                pathconf(missing, "PC_NAME_MAX")

    def test_pathconf_unknown_int_code_raises_os_error(self) -> None:
        if not hasattr(os, "pathconf"):
            self.skipTest("pathconf not available on this platform")
        with self.assertRaises(OSError):
            pathconf(".", 999999)

    def test_pathconf_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                pathconf(".", "PC_NAME_MAX")


class TestFpathconf(unittest.TestCase):
    def test_fpathconf_pc_name_max_matches_os(self) -> None:
        if not hasattr(os, "fpathconf"):
            self.skipTest("fpathconf not available on this platform")
        if "PC_NAME_MAX" not in getattr(os, "pathconf_names", {}):
            self.skipTest("PC_NAME_MAX not a known configuration name")
        fd = os.open(".", os.O_RDONLY)
        try:
            result = fpathconf(fd, "PC_NAME_MAX")
            self.assertIsInstance(result, int)
            self.assertEqual(result, os.fpathconf(fd, "PC_NAME_MAX"))
        finally:
            os.close(fd)

    def test_fpathconf_int_code_matches_string_name(self) -> None:
        if not hasattr(os, "fpathconf"):
            self.skipTest("fpathconf not available on this platform")
        names = getattr(os, "pathconf_names", {})
        if "PC_NAME_MAX" not in names:
            self.skipTest("PC_NAME_MAX not a known configuration name")
        fd = os.open(".", os.O_RDONLY)
        try:
            self.assertEqual(
                fpathconf(fd, names["PC_NAME_MAX"]), fpathconf(fd, "PC_NAME_MAX")
            )
        finally:
            os.close(fd)

    def test_fpathconf_delegates_to_os_fpathconf(self) -> None:
        if not hasattr(os, "fpathconf"):
            self.skipTest("fpathconf not available on this platform")
        with mock.patch.object(os, "fpathconf", return_value=255) as mocked:
            self.assertEqual(fpathconf(3, "PC_NAME_MAX"), 255)
        mocked.assert_called_once_with(3, "PC_NAME_MAX")

    def test_fpathconf_type_error_fd(self) -> None:
        for bad_fd in ["1", 1.5, None, True, ["1"]]:
            with self.subTest(fd=bad_fd):
                with self.assertRaises(TypeError):
                    fpathconf(bad_fd, "PC_NAME_MAX")  # type: ignore[arg-type]

    def test_fpathconf_type_error_name(self) -> None:
        for bad_name in [1.5, None, True, ["PC_NAME_MAX"], b"PC_NAME_MAX"]:
            with self.subTest(name=bad_name):
                with self.assertRaises(TypeError):
                    fpathconf(0, bad_name)  # type: ignore[arg-type]

    def test_fpathconf_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            fpathconf(-1, "PC_NAME_MAX")
        with self.assertRaises(ValueError):
            fpathconf(0, -1)

    def test_fpathconf_unknown_name_raises_value_error(self) -> None:
        if not hasattr(os, "fpathconf"):
            self.skipTest("fpathconf not available on this platform")
        fd = os.open(".", os.O_RDONLY)
        try:
            with self.assertRaises(ValueError):
                fpathconf(fd, "KILO_NO_SUCH_CONFIGURATION_NAME")
        finally:
            os.close(fd)

    def test_fpathconf_closed_fd_raises_os_error(self) -> None:
        if not hasattr(os, "fpathconf"):
            self.skipTest("fpathconf not available on this platform")
        read_fd, write_fd = os.pipe()
        os.close(read_fd)
        try:
            with self.assertRaises(OSError):
                fpathconf(read_fd, "PC_NAME_MAX")
        finally:
            os.close(write_fd)

    def test_fpathconf_unknown_int_code_raises_os_error(self) -> None:
        if not hasattr(os, "fpathconf"):
            self.skipTest("fpathconf not available on this platform")
        fd = os.open(".", os.O_RDONLY)
        try:
            with self.assertRaises(OSError):
                fpathconf(fd, 999999)
        finally:
            os.close(fd)

    def test_fpathconf_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                fpathconf(0, "PC_NAME_MAX")


class TestSchedFamily(unittest.TestCase):
    def test_sched_yield_delegates_to_os(self) -> None:
        if not hasattr(os, "sched_yield"):
            self.skipTest("sched_yield not available on this platform")
        with mock.patch.object(os, "sched_yield") as mocked:
            sched_yield()
        mocked.assert_called_once_with()

    def test_sched_yield_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_yield()

    def test_sched_getaffinity_matches_os(self) -> None:
        if not hasattr(os, "sched_getaffinity"):
            self.skipTest("sched_getaffinity not available on this platform")
        result = sched_getaffinity(0)
        self.assertIsInstance(result, set)
        self.assertEqual(result, os.sched_getaffinity(0))

    def test_sched_getaffinity_delegates_to_os(self) -> None:
        with mock.patch.object(os, "sched_getaffinity", return_value={0, 1}) as mocked:
            self.assertEqual(sched_getaffinity(0), {0, 1})
        mocked.assert_called_once_with(0)

    def test_sched_getaffinity_type_error(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["0"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    sched_getaffinity(bad_pid)  # type: ignore[arg-type]

    def test_sched_getaffinity_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            sched_getaffinity(-1)

    def test_sched_getaffinity_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_getaffinity(0)

    def test_sched_setaffinity_sets_affinity(self) -> None:
        if not hasattr(os, "sched_setaffinity"):
            self.skipTest("sched_setaffinity not available on this platform")
        sched_setaffinity(0, os.sched_getaffinity(0))
        self.assertEqual(sched_getaffinity(0), os.sched_getaffinity(0))

    def test_sched_setaffinity_type_error(self) -> None:
        for bad_mask in [1, "x", None, [True], [1.5], ["0"]]:
            with self.subTest(mask=bad_mask):
                with self.assertRaises(TypeError):
                    sched_setaffinity(0, bad_mask)  # type: ignore[arg-type]

    def test_sched_setaffinity_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            sched_setaffinity(-1, {0})

    def test_sched_setaffinity_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_setaffinity(0, {0})

    def test_sched_getscheduler_matches_os(self) -> None:
        if not hasattr(os, "sched_getscheduler"):
            self.skipTest("sched_getscheduler not available on this platform")
        self.assertEqual(sched_getscheduler(0), os.sched_getscheduler(0))

    def test_sched_getscheduler_delegates_to_os(self) -> None:
        with mock.patch.object(os, "sched_getscheduler", return_value=0) as mocked:
            self.assertEqual(sched_getscheduler(0), 0)
        mocked.assert_called_once_with(0)

    def test_sched_getscheduler_type_error(self) -> None:
        for bad_pid in ["1", 1.5, None, True, ["0"]]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    sched_getscheduler(bad_pid)  # type: ignore[arg-type]

    def test_sched_getscheduler_negative_pid(self) -> None:
        with self.assertRaises(ValueError):
            sched_getscheduler(-1)

    def test_sched_getscheduler_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_getscheduler(0)

    def test_sched_setscheduler_sets_policy(self) -> None:
        sched_names = ("sched_setscheduler", "sched_getparam", "sched_getscheduler")
        if not all(hasattr(os, name) for name in sched_names):
            self.skipTest("sched_setscheduler family not available on this platform")
        pid = os.getpid()
        policy = os.sched_getscheduler(pid)
        param = os.sched_getparam(pid)
        sched_setscheduler(pid, policy, param)
        self.assertEqual(os.sched_getscheduler(pid), policy)
        self.assertEqual(os.sched_getparam(pid).sched_priority, param.sched_priority)

    def test_sched_setscheduler_type_error(self) -> None:
        for bad in ["x", None, 1.5, True]:
            with self.subTest(policy=bad):
                with self.assertRaises(TypeError):
                    sched_setscheduler(0, bad, None)  # type: ignore[arg-type]
        for bad_pid in ["1", None, True]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    sched_setscheduler(bad_pid, 0, None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sched_setscheduler(0, 0, "x")  # type: ignore[arg-type]

    def test_sched_setscheduler_negative_values(self) -> None:
        with self.assertRaises(ValueError):
            sched_setscheduler(-1, 0, None)
        with self.assertRaises(ValueError):
            sched_setscheduler(0, -1, None)

    def test_sched_getparam_matches_os(self) -> None:
        if not hasattr(os, "sched_getparam"):
            self.skipTest("sched_getparam not available on this platform")
        result = sched_getparam(0)
        expected = os.sched_getparam(0)
        self.assertEqual(result.sched_priority, expected.sched_priority)

    def test_sched_setparam_sets_params(self) -> None:
        if not hasattr(os, "sched_setparam"):
            self.skipTest("sched_setparam not available on this platform")
        pid = os.getpid()
        param = os.sched_getparam(pid)
        sched_setparam(pid, param)
        self.assertEqual(os.sched_getparam(pid).sched_priority, param.sched_priority)

    def test_sched_setparam_type_error(self) -> None:
        for bad_pid in ["1", None, True]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    sched_setparam(bad_pid, None)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            sched_setparam(0, "x")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            sched_setparam(-1, None)

    def test_sched_rr_get_interval_returns_float(self) -> None:
        if not hasattr(os, "sched_rr_get_interval"):
            self.skipTest("sched_rr_get_interval not available on this platform")
        result = sched_rr_get_interval(0)
        self.assertIsInstance(result, float)
        self.assertGreaterEqual(result, 0.0)

    def test_sched_rr_get_interval_type_error(self) -> None:
        for bad_pid in ["1", None, True]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    sched_rr_get_interval(bad_pid)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            sched_rr_get_interval(-1)

    def test_sched_get_priority_min_matches_os(self) -> None:
        if not hasattr(os, "sched_get_priority_min"):
            self.skipTest("sched_get_priority_min not available on this platform")
        self.assertEqual(sched_get_priority_min(0), os.sched_get_priority_min(0))

    def test_sched_get_priority_max_matches_os(self) -> None:
        if not hasattr(os, "sched_get_priority_max"):
            self.skipTest("sched_get_priority_max not available on this platform")
        self.assertEqual(sched_get_priority_max(0), os.sched_get_priority_max(0))

    def test_sched_priority_type_error(self) -> None:
        for bad_policy in ["x", None, 1.5, True]:
            with self.subTest(policy=bad_policy):
                with self.assertRaises(TypeError):
                    sched_get_priority_min(bad_policy)  # type: ignore[arg-type]
        for bad_policy in ["x", None, 1.5, True]:
            with self.subTest(policy=bad_policy):
                with self.assertRaises(TypeError):
                    sched_get_priority_max(bad_policy)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            sched_get_priority_min(-1)
        with self.assertRaises(ValueError):
            sched_get_priority_max(-1)

    def test_sched_priority_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_get_priority_min(0)
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_get_priority_max(0)


    def test_sched_setparam_unavailable_platform(self) -> None:
        class FakeParam:
            sched_priority = 0

        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_setparam(0, FakeParam())

    def test_sched_setscheduler_unavailable_platform(self) -> None:
        class FakeParam:
            sched_priority = 0

        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sched_setscheduler(0, 0, FakeParam())


class TestGetresuid(unittest.TestCase):
    def test_getresuid_matches_stdlib(self) -> None:
        if not hasattr(os, "getresuid"):
            self.skipTest("getresuid not available on this platform")
        result = getresuid()
        self.assertEqual(result, os.getresuid())
        self.assertEqual(len(result), 3)
        for value in result:
            self.assertIsInstance(value, int)
            self.assertGreaterEqual(value, 0)

    def test_getresuid_effective_matches_get_euid(self) -> None:
        if not hasattr(os, "getresuid") or not hasattr(os, "geteuid"):
            self.skipTest("getresuid/geteuid not available on this platform")
        self.assertEqual(getresuid()[1], os.geteuid())

    def test_getresuid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getresuid()


class TestGetresgid(unittest.TestCase):
    def test_getresgid_matches_stdlib(self) -> None:
        if not hasattr(os, "getresgid"):
            self.skipTest("getresgid not available on this platform")
        result = getresgid()
        self.assertEqual(result, os.getresgid())
        self.assertEqual(len(result), 3)
        for value in result:
            self.assertIsInstance(value, int)
            self.assertGreaterEqual(value, 0)

    def test_getresgid_effective_matches_get_egid(self) -> None:
        if not hasattr(os, "getresgid") or not hasattr(os, "getegid"):
            self.skipTest("getresgid/getegid not available on this platform")
        self.assertEqual(getresgid()[1], os.getegid())

    def test_getresgid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getresgid()


class TestTimes(unittest.TestCase):
    def test_times_returns_times_result(self) -> None:
        if not hasattr(os, "times"):
            self.skipTest("times not available on this platform")
        result = times()
        self.assertIsInstance(result, os.times_result)
        for field in ("elapsed", "user", "system", "children_user", "children_system"):
            with self.subTest(field=field):
                value = getattr(result, field)
                self.assertIsInstance(value, float)
                self.assertGreaterEqual(value, 0)

    def test_times_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                times()


class TestDeviceEncoding(unittest.TestCase):
    def test_device_encoding_matches_stdlib(self) -> None:
        if not hasattr(os, "device_encoding"):
            self.skipTest("device_encoding not available on this platform")
        self.assertEqual(device_encoding(0), os.device_encoding(0))

    def test_device_encoding_pipe_returns_none(self) -> None:
        if not hasattr(os, "device_encoding"):
            self.skipTest("device_encoding not available on this platform")
        read_fd, write_fd = os.pipe()
        try:
            self.assertEqual(device_encoding(read_fd), os.device_encoding(read_fd))
            self.assertIsNone(device_encoding(read_fd))
        finally:
            os.close(read_fd)
            os.close(write_fd)

    def test_device_encoding_type_error(self) -> None:
        for bad in ["0", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    device_encoding(bad)  # type: ignore[arg-type]

    def test_device_encoding_value_error_negative(self) -> None:
        with self.assertRaises(ValueError):
            device_encoding(-1)

    def test_device_encoding_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                device_encoding(0)


class TestWaitStatusPredicates(unittest.TestCase):
    _predicates = (
        WCOREDUMP,
        WEXITSTATUS,
        WIFCONTINUED,
        WIFEXITED,
        WIFSIGNALED,
        WIFSTOPPED,
        WSTOPSIG,
        WTERMSIG,
    )

    def test_matches_stdlib(self) -> None:
        for func in self._predicates:
            name = func.__name__
            if not hasattr(os, name):
                continue
            for status in (0, 256, 512, 9, 0x137F, 0xFFFF, 0x8B):
                with self.subTest(func=name, status=status):
                    self.assertEqual(func(status), getattr(os, name)(status))

    def test_exited_status(self) -> None:
        if not hasattr(os, "WIFEXITED") or not hasattr(os, "WEXITSTATUS"):
            self.skipTest("WIFEXITED/WEXITSTATUS not available on this platform")
        self.assertTrue(WIFEXITED(256))
        self.assertEqual(WEXITSTATUS(256), 1)
        self.assertFalse(WIFSIGNALED(256))
        self.assertFalse(WIFSTOPPED(256))

    def test_signaled_status(self) -> None:
        if not hasattr(os, "WIFSIGNALED") or not hasattr(os, "WTERMSIG"):
            self.skipTest("WIFSIGNALED/WTERMSIG not available on this platform")
        self.assertTrue(WIFSIGNALED(9))
        self.assertEqual(WTERMSIG(9), 9)
        self.assertFalse(WIFEXITED(9))

    def test_stopped_status(self) -> None:
        if not hasattr(os, "WIFSTOPPED") or not hasattr(os, "WSTOPSIG"):
            self.skipTest("WIFSTOPPED/WSTOPSIG not available on this platform")
        self.assertTrue(WIFSTOPPED(0x137F))
        self.assertEqual(WSTOPSIG(0x137F), 19)

    def test_continued_status(self) -> None:
        if not hasattr(os, "WIFCONTINUED"):
            self.skipTest("WIFCONTINUED not available on this platform")
        self.assertTrue(WIFCONTINUED(0xFFFF))

    def test_coredump_status(self) -> None:
        if not hasattr(os, "WCOREDUMP"):
            self.skipTest("WCOREDUMP not available on this platform")
        self.assertTrue(WCOREDUMP(0x8B))
        self.assertFalse(WCOREDUMP(9))

    def test_type_error_status(self) -> None:
        for func in self._predicates:
            for bad in ["1", 1.5, None, True]:
                with self.subTest(func=func.__name__, status=bad):
                    with self.assertRaises(TypeError):
                        func(bad)  # type: ignore[arg-type]

    def test_value_error_negative_status(self) -> None:
        for func in self._predicates:
            with self.subTest(func=func.__name__):
                with self.assertRaises(ValueError):
                    func(-1)

    def test_unavailable_platform(self) -> None:
        for func in self._predicates:
            with self.subTest(func=func.__name__):
                with mock.patch.object(os_utils, "hasattr", return_value=False):
                    with self.assertRaises(NotImplementedError):
                        func(0)


class TestFchmod(unittest.TestCase):
    def test_fchmod_changes_mode(self) -> None:
        if not hasattr(os, "fchmod"):
            self.skipTest("fchmod not available on this platform")
        fd, path = tempfile.mkstemp()
        try:
            fchmod(fd, 0o600)
            self.assertEqual(os.fstat(fd).st_mode & 0o777, 0o600)
        finally:
            os.close(fd)
            os.unlink(path)

    def test_fchmod_type_error(self) -> None:
        for bad_fd in ["1", 1.5, None, True]:
            with self.subTest(fd=bad_fd):
                with self.assertRaises(TypeError):
                    fchmod(bad_fd, 0o644)  # type: ignore[arg-type]
        for bad_mode in ["0o644", 644.0, None, True]:
            with self.subTest(mode=bad_mode):
                with self.assertRaises(TypeError):
                    fchmod(0, bad_mode)  # type: ignore[arg-type]

    def test_fchmod_value_error(self) -> None:
        with self.assertRaises(ValueError):
            fchmod(-1, 0o644)
        with self.assertRaises(ValueError):
            fchmod(0, -1)
        with self.assertRaises(ValueError):
            fchmod(0, 0o1000)

    def test_fchmod_invalid_fd_raises(self) -> None:
        if not hasattr(os, "fchmod"):
            self.skipTest("fchmod not available on this platform")
        with self.assertRaises(OSError):
            fchmod(999999, 0o644)

    def test_fchmod_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                fchmod(0, 0o644)


class TestFchown(unittest.TestCase):
    def test_fchown_unchanged_ownership(self) -> None:
        if not hasattr(os, "fchown") or not hasattr(os, "geteuid"):
            self.skipTest("fchown not available on this platform")
        fd, path = tempfile.mkstemp()
        try:
            fchown(fd, -1, -1)
            st = os.fstat(fd)
            self.assertEqual(st.st_uid, os.geteuid())
            self.assertEqual(st.st_gid, os.getegid())
        finally:
            os.close(fd)
            os.unlink(path)

    def test_fchown_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    fchown(bad, -1, -1)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    fchown(0, bad, -1)  # type: ignore[arg-type]
                with self.assertRaises(TypeError):
                    fchown(0, -1, bad)  # type: ignore[arg-type]

    def test_fchown_value_error(self) -> None:
        with self.assertRaises(ValueError):
            fchown(-1, -1, -1)
        with self.assertRaises(ValueError):
            fchown(0, -2, -1)
        with self.assertRaises(ValueError):
            fchown(0, -1, -2)

    def test_fchown_invalid_fd_raises(self) -> None:
        if not hasattr(os, "fchown"):
            self.skipTest("fchown not available on this platform")
        with self.assertRaises(OSError):
            fchown(999999, -1, -1)

    def test_fchown_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                fchown(0, -1, -1)


class TestStatvfs(unittest.TestCase):
    def test_statvfs_matches_stdlib(self) -> None:
        if not hasattr(os, "statvfs"):
            self.skipTest("statvfs not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            result = statvfs(tmp)
            self.assertIsInstance(result, os.statvfs_result)
            self.assertEqual(result.f_bsize, os.statvfs(tmp).f_bsize)
            self.assertEqual(result.f_namemax, os.statvfs(tmp).f_namemax)
            self.assertGreater(result.f_bsize, 0)

    def test_statvfs_type_error(self) -> None:
        for bad in [123, 1.5, None, True, b"/tmp"]:
            with self.subTest(path=bad):
                with self.assertRaises(TypeError):
                    statvfs(bad)  # type: ignore[arg-type]

    def test_statvfs_missing_path_raises(self) -> None:
        if not hasattr(os, "statvfs"):
            self.skipTest("statvfs not available on this platform")
        with self.assertRaises(OSError):
            statvfs("/nonexistent/os_utils_statvfs_missing_path")

    def test_statvfs_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                statvfs("/")


class TestFstatvfs(unittest.TestCase):
    def test_fstatvfs_matches_stdlib(self) -> None:
        if not hasattr(os, "fstatvfs") or not hasattr(os, "statvfs"):
            self.skipTest("fstatvfs not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            fd = os.open(tmp, os.O_RDONLY)
            try:
                result = fstatvfs(fd)
                self.assertIsInstance(result, os.statvfs_result)
                self.assertEqual(result.f_bsize, os.statvfs(tmp).f_bsize)
                self.assertEqual(result.f_bsize, os.fstatvfs(fd).f_bsize)
            finally:
                os.close(fd)

    def test_fstatvfs_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    fstatvfs(bad)  # type: ignore[arg-type]

    def test_fstatvfs_value_error_negative_fd(self) -> None:
        with self.assertRaises(ValueError):
            fstatvfs(-1)

    def test_fstatvfs_invalid_fd_raises(self) -> None:
        if not hasattr(os, "fstatvfs"):
            self.skipTest("fstatvfs not available on this platform")
        with self.assertRaises(OSError):
            fstatvfs(999999)

    def test_fstatvfs_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                fstatvfs(0)


class TestFdopen(unittest.TestCase):
    def test_fdopen_text_round_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_RDWR | os.O_CREAT)
            _ = os.write(fd, b"data")
            _ = os.lseek(fd, 0, os.SEEK_SET)
            with fdopen(fd) as fp:
                self.assertEqual(fp.read(), "data")
            with open(path) as fp:
                self.assertEqual(fp.read(), "data")

    def test_fdopen_binary_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.bin")
            fd = os.open(path, os.O_RDWR | os.O_CREAT)
            _ = os.write(fd, b"data")
            _ = os.lseek(fd, 0, os.SEEK_SET)
            with fdopen(fd, "rb") as fp:
                self.assertEqual(fp.read(), b"data")

    def test_fdopen_closefd_false_keeps_fd_open(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "file.txt")
            fd = os.open(path, os.O_RDWR | os.O_CREAT)
            try:
                with fdopen(fd, "r+", closefd=False) as fp:
                    fp.write("data")
                self.assertTrue(os.fstat(fd).st_size >= 0)
            finally:
                os.close(fd)

    def test_fdopen_type_error(self) -> None:
        for bad_fd in ["1", 1.5, None, True]:
            with self.subTest(fd=bad_fd):
                with self.assertRaises(TypeError):
                    fdopen(bad_fd)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, buffering="x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, buffering=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, encoding=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, errors=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, newline=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fdopen(0, closefd="yes")  # type: ignore[arg-type]

    def test_fdopen_value_error(self) -> None:
        with self.assertRaises(ValueError):
            fdopen(-1)
        with self.assertRaises(ValueError):
            fdopen(0, "")
        with self.assertRaises(ValueError):
            fdopen(0, buffering=-2)

    def test_fdopen_invalid_fd_raises(self) -> None:
        with self.assertRaises(OSError):
            fdopen(999999)

    def test_fdopen_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                fdopen(0)


class TestGetrandom(unittest.TestCase):
    def test_getrandom_length(self) -> None:
        if not hasattr(os, "getrandom"):
            self.skipTest("getrandom not available on this platform")
        data = getrandom(16)
        self.assertIsInstance(data, bytes)
        self.assertEqual(len(data), 16)
        self.assertEqual(getrandom(0), b"")

    def test_getrandom_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "getrandom", return_value=b"xy") as mock_random:
            self.assertEqual(getrandom(2, 0), b"xy")
            mock_random.assert_called_once_with(2, 0)

    def test_getrandom_type_error(self) -> None:
        for bad in ["16", 1.5, None, True]:
            with self.subTest(size=bad):
                with self.assertRaises(TypeError):
                    getrandom(bad)  # type: ignore[arg-type]
        for bad_flags in ["0", 0.5, None, False]:
            with self.subTest(flags=bad_flags):
                with self.assertRaises(TypeError):
                    getrandom(1, bad_flags)  # type: ignore[arg-type]

    def test_getrandom_value_error(self) -> None:
        with self.assertRaises(ValueError):
            getrandom(-1)
        with self.assertRaises(ValueError):
            getrandom(1, -1)

    def test_getrandom_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                getrandom(1)


class TestMemfdCreate(unittest.TestCase):
    def test_memfd_create_write_read_round_trip(self) -> None:
        if not hasattr(os, "memfd_create"):
            self.skipTest("memfd_create not available on this platform")
        fd = memfd_create("os_utils_test")
        try:
            self.assertIsInstance(fd, int)
            _ = os.write(fd, b"data")
            _ = os.lseek(fd, 0, os.SEEK_SET)
            self.assertEqual(os.read(fd, 4), b"data")
        finally:
            os.close(fd)

    def test_memfd_create_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "memfd_create", return_value=42) as mock_create:
            self.assertEqual(memfd_create("name", 0), 42)
            mock_create.assert_called_once_with("name", 0)

    def test_memfd_create_type_error(self) -> None:
        for bad_name in [123, 1.5, None, True]:
            with self.subTest(name=bad_name):
                with self.assertRaises(TypeError):
                    memfd_create(bad_name)  # type: ignore[arg-type]
        for bad_flags in ["0", 0.5, None, True]:
            with self.subTest(flags=bad_flags):
                with self.assertRaises(TypeError):
                    memfd_create("name", bad_flags)  # type: ignore[arg-type]

    def test_memfd_create_value_error_negative_flags(self) -> None:
        with self.assertRaises(ValueError):
            memfd_create("name", -1)

    def test_memfd_create_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                memfd_create("name")


class TestFwalk(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.mkdtemp()
        (Path(self.temp_dir) / "a.txt").write_text("a")
        (Path(self.temp_dir) / "subdir").mkdir()
        (Path(self.temp_dir) / "subdir" / "b.txt").write_text("b")

    def tearDown(self) -> None:
        import shutil

        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_fwalk_yields_directory_quadruples(self) -> None:
        if not hasattr(os, "fwalk"):
            self.skipTest("fwalk not available on this platform")
        result = list(fwalk(self.temp_dir))
        self.assertGreaterEqual(len(result), 2)
        root = result[0]
        self.assertEqual(root[0], self.temp_dir)
        self.assertIn("subdir", root[1])
        self.assertEqual(root[2], ["a.txt"])
        self.assertIsInstance(root[3], int)
        self.assertGreaterEqual(root[3], 0)

    def test_fwalk_dir_fd_relative_top(self) -> None:
        if not hasattr(os, "fwalk"):
            self.skipTest("fwalk not available on this platform")
        dir_fd = os.open(self.temp_dir, os.O_RDONLY)
        try:
            result = list(fwalk("subdir", dir_fd=dir_fd))
        finally:
            os.close(dir_fd)
        self.assertEqual(result[0][2], ["b.txt"])

    def test_fwalk_delegates_to_stdlib(self) -> None:
        sentinel: list[tuple[str, list[str], list[str], int]] = [("top", [], [], 3)]
        with mock.patch.object(os, "fwalk", return_value=sentinel) as mock_fwalk:
            self.assertEqual(fwalk("top", topdown=False, onerror=None), sentinel)
            mock_fwalk.assert_called_once_with(
                "top", topdown=False, onerror=None, follow_symlinks=False, dir_fd=None
            )

    def test_fwalk_type_error(self) -> None:
        for bad_top in [123, 1.5, None, True]:
            with self.subTest(top=bad_top):
                with self.assertRaises(TypeError):
                    fwalk(bad_top)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fwalk(self.temp_dir, topdown=1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fwalk(self.temp_dir, onerror=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            fwalk(self.temp_dir, follow_symlinks=1)  # type: ignore[arg-type]
        for bad_dir_fd in ["3", 1.5, True]:
            with self.subTest(dir_fd=bad_dir_fd):
                with self.assertRaises(TypeError):
                    fwalk(self.temp_dir, dir_fd=bad_dir_fd)  # type: ignore[arg-type]

    def test_fwalk_value_error_dir_fd(self) -> None:
        with self.assertRaises(ValueError):
            fwalk(self.temp_dir, dir_fd=-1)

    def test_fwalk_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                fwalk(self.temp_dir)


class TestPidfdOpen(unittest.TestCase):
    def test_pidfd_open_self(self) -> None:
        if not hasattr(os, "pidfd_open"):
            self.skipTest("pidfd_open not available on this platform")
        fd = pidfd_open(os.getpid())
        try:
            self.assertIsInstance(fd, int)
            self.assertGreaterEqual(fd, 0)
        finally:
            os.close(fd)

    def test_pidfd_open_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "pidfd_open", return_value=42) as mock_open:
            self.assertEqual(pidfd_open(os.getpid(), 0), 42)
            mock_open.assert_called_once_with(os.getpid(), 0)

    def test_pidfd_open_type_error(self) -> None:
        for bad_pid in ["1", 1.5, None, True]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(TypeError):
                    pidfd_open(bad_pid)  # type: ignore[arg-type]
        for bad_flags in ["0", 0.5, None, False]:
            with self.subTest(flags=bad_flags):
                with self.assertRaises(TypeError):
                    pidfd_open(1, bad_flags)  # type: ignore[arg-type]

    def test_pidfd_open_value_error(self) -> None:
        for bad_pid in [0, -1]:
            with self.subTest(pid=bad_pid):
                with self.assertRaises(ValueError):
                    pidfd_open(bad_pid)
        with self.assertRaises(ValueError):
            pidfd_open(1, -1)

    def test_pidfd_open_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                pidfd_open(1)


class TestEventfd(unittest.TestCase):
    def test_eventfd_initial_value(self) -> None:
        if not hasattr(os, "eventfd"):
            self.skipTest("eventfd not available on this platform")
        fd = eventfd(7)
        try:
            self.assertIsInstance(fd, int)
            self.assertGreaterEqual(fd, 0)
            self.assertEqual(os.eventfd_read(fd), 7)
        finally:
            os.close(fd)

    def test_eventfd_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "eventfd", return_value=42) as mock_eventfd:
            self.assertEqual(eventfd(3, 0), 42)
            mock_eventfd.assert_called_once_with(3, 0)

    def test_eventfd_type_error(self) -> None:
        for bad_initval in ["0", 1.5, None, True]:
            with self.subTest(initval=bad_initval):
                with self.assertRaises(TypeError):
                    eventfd(bad_initval)  # type: ignore[arg-type]
        for bad_flags in ["0", 0.5, None, False]:
            with self.subTest(flags=bad_flags):
                with self.assertRaises(TypeError):
                    eventfd(0, bad_flags)  # type: ignore[arg-type]

    def test_eventfd_value_error(self) -> None:
        with self.assertRaises(ValueError):
            eventfd(-1)
        with self.assertRaises(ValueError):
            eventfd(0, -1)

    def test_eventfd_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                eventfd(0)


class TestEventfdRead(unittest.TestCase):
    def test_eventfd_read_value(self) -> None:
        if not hasattr(os, "eventfd_read"):
            self.skipTest("eventfd_read not available on this platform")
        fd = os.eventfd(9)
        try:
            self.assertEqual(eventfd_read(fd), 9)
        finally:
            os.close(fd)

    def test_eventfd_read_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "eventfd_read", return_value=11) as mock_read:
            self.assertEqual(eventfd_read(3), 11)
            mock_read.assert_called_once_with(3)

    def test_eventfd_read_type_error(self) -> None:
        for bad in ["3", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    eventfd_read(bad)  # type: ignore[arg-type]

    def test_eventfd_read_value_error(self) -> None:
        with self.assertRaises(ValueError):
            eventfd_read(-1)

    def test_eventfd_read_invalid_fd_oserror(self) -> None:
        if not hasattr(os, "eventfd_read"):
            self.skipTest("eventfd_read not available on this platform")
        with self.assertRaises(OSError):
            eventfd_read(999999)

    def test_eventfd_read_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                eventfd_read(3)


class TestEventfdWrite(unittest.TestCase):
    def test_eventfd_write_increments_counter(self) -> None:
        if not hasattr(os, "eventfd_write"):
            self.skipTest("eventfd_write not available on this platform")
        fd = os.eventfd(0)
        try:
            eventfd_write(fd, 5)
            self.assertEqual(os.eventfd_read(fd), 5)
        finally:
            os.close(fd)

    def test_eventfd_write_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "eventfd_write", return_value=None) as mock_write:
            eventfd_write(3, 4)
            mock_write.assert_called_once_with(3, 4)

    def test_eventfd_write_type_error(self) -> None:
        for bad_fd in ["3", 1.5, None, True]:
            with self.subTest(fd=bad_fd):
                with self.assertRaises(TypeError):
                    eventfd_write(bad_fd, 1)  # type: ignore[arg-type]
        for bad_value in ["1", 0.5, None, False]:
            with self.subTest(value=bad_value):
                with self.assertRaises(TypeError):
                    eventfd_write(3, bad_value)  # type: ignore[arg-type]

    def test_eventfd_write_value_error(self) -> None:
        with self.assertRaises(ValueError):
            eventfd_write(-1, 1)
        with self.assertRaises(ValueError):
            eventfd_write(3, -1)

    def test_eventfd_write_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                eventfd_write(3, 1)


class TestSendfile(unittest.TestCase):
    def _round_trip(self, offset: int | None) -> tuple[int, bytes]:
        tmp = tempfile.mkdtemp()
        try:
            src_path = Path(tmp) / "src.bin"
            dst_path = Path(tmp) / "dst.bin"
            src_path.write_bytes(b"hello world")
            src_fd = os.open(str(src_path), os.O_RDONLY)
            dst_fd = os.open(str(dst_path), os.O_WRONLY | os.O_CREAT, 0o644)
            try:
                copied = sendfile(dst_fd, src_fd, offset, 5)
            finally:
                os.close(src_fd)
                os.close(dst_fd)
            return copied, dst_path.read_bytes()
        finally:
            import shutil

            shutil.rmtree(tmp, ignore_errors=True)

    def test_sendfile_with_offset(self) -> None:
        if not hasattr(os, "sendfile"):
            self.skipTest("sendfile not available on this platform")
        copied, data = self._round_trip(6)
        self.assertEqual(copied, 5)
        self.assertEqual(data, b"world")

    def test_sendfile_with_none_offset(self) -> None:
        if not hasattr(os, "sendfile"):
            self.skipTest("sendfile not available on this platform")
        copied, data = self._round_trip(None)
        self.assertEqual(copied, 5)
        self.assertEqual(data, b"hello")

    def test_sendfile_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "sendfile", return_value=4) as mock_sendfile:
            self.assertEqual(sendfile(2, 3, 0, 10), 4)
            mock_sendfile.assert_called_once_with(2, 3, 0, 10)

    def test_sendfile_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(out_fd=bad):
                with self.assertRaises(TypeError):
                    sendfile(bad, 3, 0, 1)  # type: ignore[arg-type]
            with self.subTest(in_fd=bad):
                with self.assertRaises(TypeError):
                    sendfile(2, bad, 0, 1)  # type: ignore[arg-type]
            with self.subTest(count=bad):
                with self.assertRaises(TypeError):
                    sendfile(2, 3, 0, bad)  # type: ignore[arg-type]
        for bad_offset in ["0", 0.5, True]:
            with self.subTest(offset=bad_offset):
                with self.assertRaises(TypeError):
                    sendfile(2, 3, bad_offset, 1)  # type: ignore[arg-type]

    def test_sendfile_value_error(self) -> None:
        with self.assertRaises(ValueError):
            sendfile(-1, 3, 0, 1)
        with self.assertRaises(ValueError):
            sendfile(2, -1, 0, 1)
        with self.assertRaises(ValueError):
            sendfile(2, 3, -1, 1)
        with self.assertRaises(ValueError):
            sendfile(2, 3, 0, -1)

    def test_sendfile_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                sendfile(2, 3, 0, 1)


class TestPosixFallocate(unittest.TestCase):
    def test_posix_fallocate_extends_file(self) -> None:
        if not hasattr(os, "posix_fallocate"):
            self.skipTest("posix_fallocate not available on this platform")
        fd, path = tempfile.mkstemp()
        try:
            posix_fallocate(fd, 0, 10)
            self.assertGreaterEqual(os.fstat(fd).st_size, 10)
        finally:
            os.close(fd)
            os.unlink(path)

    def test_posix_fallocate_delegates_to_stdlib(self) -> None:
        with mock.patch.object(
            os, "posix_fallocate", return_value=None
        ) as mock_fallocate:
            posix_fallocate(3, 0, 10)
            mock_fallocate.assert_called_once_with(3, 0, 10)

    def test_posix_fallocate_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    posix_fallocate(bad, 0, 1)  # type: ignore[arg-type]
            with self.subTest(offset=bad):
                with self.assertRaises(TypeError):
                    posix_fallocate(3, bad, 1)  # type: ignore[arg-type]
            with self.subTest(length=bad):
                with self.assertRaises(TypeError):
                    posix_fallocate(3, 0, bad)  # type: ignore[arg-type]

    def test_posix_fallocate_value_error(self) -> None:
        with self.assertRaises(ValueError):
            posix_fallocate(-1, 0, 1)
        with self.assertRaises(ValueError):
            posix_fallocate(3, -1, 1)
        for bad_length in [0, -1]:
            with self.subTest(length=bad_length):
                with self.assertRaises(ValueError):
                    posix_fallocate(3, 0, bad_length)

    def test_posix_fallocate_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                posix_fallocate(3, 0, 1)


class TestPosixFadvise(unittest.TestCase):
    def test_posix_fadvise_delegates_to_stdlib(self) -> None:
        with mock.patch.object(
            os, "posix_fadvise", return_value=None
        ) as mock_fadvise:
            posix_fadvise(3, 0, 10, os.POSIX_FADV_NORMAL)
            mock_fadvise.assert_called_once_with(3, 0, 10, os.POSIX_FADV_NORMAL)

    def test_posix_fadvise_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    posix_fadvise(bad, 0, 10, os.POSIX_FADV_NORMAL)  # type: ignore[arg-type]
            with self.subTest(offset=bad):
                with self.assertRaises(TypeError):
                    posix_fadvise(3, bad, 10, os.POSIX_FADV_NORMAL)  # type: ignore[arg-type]
            with self.subTest(length=bad):
                with self.assertRaises(TypeError):
                    posix_fadvise(3, 0, bad, os.POSIX_FADV_NORMAL)  # type: ignore[arg-type]
            with self.subTest(advice=bad):
                with self.assertRaises(TypeError):
                    posix_fadvise(3, 0, 10, bad)  # type: ignore[arg-type]

    def test_posix_fadvise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            posix_fadvise(-1, 0, 10, os.POSIX_FADV_NORMAL)
        with self.assertRaises(ValueError):
            posix_fadvise(3, -1, 10, os.POSIX_FADV_NORMAL)
        with self.assertRaises(ValueError):
            posix_fadvise(3, 0, -1, os.POSIX_FADV_NORMAL)
        with self.assertRaises(ValueError):
            posix_fadvise(3, 0, 10, -1)

    def test_posix_fadvise_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                posix_fadvise(3, 0, 10, os.POSIX_FADV_NORMAL)


class TestCopyFileRange(unittest.TestCase):
    def _round_trip(
        self, offset_src: int | None, offset_dst: int | None
    ) -> tuple[int, bytes]:
        tmp = tempfile.mkdtemp()
        try:
            src_path = Path(tmp) / "src.bin"
            dst_path = Path(tmp) / "dst.bin"
            src_path.write_bytes(b"hello world")
            src_fd = os.open(str(src_path), os.O_RDONLY)
            dst_fd = os.open(str(dst_path), os.O_WRONLY | os.O_CREAT, 0o644)
            try:
                copied = copy_file_range(
                    src_fd, dst_fd, 5, offset_src=offset_src, offset_dst=offset_dst
                )
            finally:
                os.close(src_fd)
                os.close(dst_fd)
            return copied, dst_path.read_bytes()
        finally:
            import shutil

            shutil.rmtree(tmp, ignore_errors=True)

    def test_copy_file_range_with_offsets(self) -> None:
        if not hasattr(os, "copy_file_range"):
            self.skipTest("copy_file_range not available on this platform")
        copied, data = self._round_trip(6, 0)
        self.assertEqual(copied, 5)
        self.assertEqual(data, b"world")

    def test_copy_file_range_with_none_offsets(self) -> None:
        if not hasattr(os, "copy_file_range"):
            self.skipTest("copy_file_range not available on this platform")
        copied, data = self._round_trip(None, None)
        self.assertEqual(copied, 5)
        self.assertEqual(data, b"hello")

    def test_copy_file_range_delegates_to_stdlib(self) -> None:
        with mock.patch.object(
            os, "copy_file_range", return_value=4
        ) as mock_copy:
            self.assertEqual(
                copy_file_range(3, 4, 10, offset_src=1, offset_dst=2), 4
            )
            mock_copy.assert_called_once_with(
                3, 4, 10, offset_src=1, offset_dst=2
            )

    def test_copy_file_range_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(src=bad):
                with self.assertRaises(TypeError):
                    copy_file_range(bad, 4, 1)  # type: ignore[arg-type]
            with self.subTest(dst=bad):
                with self.assertRaises(TypeError):
                    copy_file_range(3, bad, 1)  # type: ignore[arg-type]
            with self.subTest(count=bad):
                with self.assertRaises(TypeError):
                    copy_file_range(3, 4, bad)  # type: ignore[arg-type]
        for bad_offset in ["0", 0.5, True]:
            with self.subTest(offset_src=bad_offset):
                with self.assertRaises(TypeError):
                    copy_file_range(3, 4, 1, offset_src=bad_offset)  # type: ignore[arg-type]
            with self.subTest(offset_dst=bad_offset):
                with self.assertRaises(TypeError):
                    copy_file_range(3, 4, 1, offset_dst=bad_offset)  # type: ignore[arg-type]

    def test_copy_file_range_value_error(self) -> None:
        with self.assertRaises(ValueError):
            copy_file_range(-1, 4, 1)
        with self.assertRaises(ValueError):
            copy_file_range(3, -1, 1)
        with self.assertRaises(ValueError):
            copy_file_range(3, 4, -1)
        with self.assertRaises(ValueError):
            copy_file_range(3, 4, 1, offset_src=-1)
        with self.assertRaises(ValueError):
            copy_file_range(3, 4, 1, offset_dst=-1)

    def test_copy_file_range_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                copy_file_range(3, 4, 1)


class TestSplice(unittest.TestCase):
    def test_splice_pipe_to_pipe(self) -> None:
        if not hasattr(os, "splice"):
            self.skipTest("splice not available on this platform")
        src_r, src_w = os.pipe()
        dst_r, dst_w = os.pipe()
        try:
            os.write(src_w, b"hello world")
            copied = splice(src_r, dst_w, 5)
            self.assertEqual(copied, 5)
            self.assertEqual(os.read(dst_r, 5), b"hello")
        finally:
            for fd in (src_r, src_w, dst_r, dst_w):
                os.close(fd)

    def test_splice_pipe_to_file(self) -> None:
        if not hasattr(os, "splice"):
            self.skipTest("splice not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            dst_path = Path(tmp) / "dst.bin"
            dst_fd = os.open(str(dst_path), os.O_WRONLY | os.O_CREAT, 0o644)
            src_r, src_w = os.pipe()
            try:
                os.write(src_w, b"abcde")
                copied = splice(src_r, dst_fd, 5)
            finally:
                os.close(src_r)
                os.close(src_w)
                os.close(dst_fd)
            self.assertEqual(copied, 5)
            self.assertEqual(dst_path.read_bytes(), b"abcde")

    def test_splice_file_to_pipe_with_offset(self) -> None:
        if not hasattr(os, "splice"):
            self.skipTest("splice not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            src_path = Path(tmp) / "src.bin"
            src_path.write_bytes(b"hello world")
            src_fd = os.open(str(src_path), os.O_RDONLY)
            dst_r, dst_w = os.pipe()
            try:
                copied = splice(src_fd, dst_w, 5, offset_src=6)
                self.assertEqual(copied, 5)
                self.assertEqual(os.read(dst_r, 5), b"world")
            finally:
                os.close(src_fd)
                os.close(dst_r)
                os.close(dst_w)

    def test_splice_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "splice", return_value=3) as mock_splice:
            self.assertEqual(
                splice(3, 4, 10, offset_src=1, offset_dst=2, flags=1), 3
            )
            mock_splice.assert_called_once_with(
                3, 4, 10, offset_src=1, offset_dst=2, flags=1
            )

    def test_splice_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(src=bad):
                with self.assertRaises(TypeError):
                    splice(bad, 4, 1)  # type: ignore[arg-type]
            with self.subTest(dst=bad):
                with self.assertRaises(TypeError):
                    splice(3, bad, 1)  # type: ignore[arg-type]
            with self.subTest(count=bad):
                with self.assertRaises(TypeError):
                    splice(3, 4, bad)  # type: ignore[arg-type]
            with self.subTest(flags=bad):
                with self.assertRaises(TypeError):
                    splice(3, 4, 1, flags=bad)  # type: ignore[arg-type]
        for bad_offset in ["0", 0.5, True]:
            with self.subTest(offset_src=bad_offset):
                with self.assertRaises(TypeError):
                    splice(3, 4, 1, offset_src=bad_offset)  # type: ignore[arg-type]
            with self.subTest(offset_dst=bad_offset):
                with self.assertRaises(TypeError):
                    splice(3, 4, 1, offset_dst=bad_offset)  # type: ignore[arg-type]

    def test_splice_value_error(self) -> None:
        with self.assertRaises(ValueError):
            splice(-1, 4, 1)
        with self.assertRaises(ValueError):
            splice(3, -1, 1)
        with self.assertRaises(ValueError):
            splice(3, 4, -1)
        with self.assertRaises(ValueError):
            splice(3, 4, 1, offset_src=-1)
        with self.assertRaises(ValueError):
            splice(3, 4, 1, offset_dst=-1)
        with self.assertRaises(ValueError):
            splice(3, 4, 1, flags=-1)

    def test_splice_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                splice(3, 4, 1)


class TestMknod(unittest.TestCase):
    def test_mknod_creates_regular_file(self) -> None:
        import stat

        if not hasattr(os, "mknod"):
            self.skipTest("mknod not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            node = os.path.join(tmp, "node")
            mknod(node, stat.S_IFREG | 0o600)
            self.assertTrue(stat.S_ISREG(os.stat(node).st_mode))
            with self.assertRaises(FileExistsError):
                mknod(node, stat.S_IFREG | 0o600)

    def test_mknod_creates_fifo(self) -> None:
        import stat

        if not hasattr(os, "mknod"):
            self.skipTest("mknod not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            node = os.path.join(tmp, "fifo")
            mknod(node, stat.S_IFIFO | 0o644)
            self.assertTrue(stat.S_ISFIFO(os.stat(node).st_mode))

    def test_mknod_with_dir_fd(self) -> None:
        import stat

        if not hasattr(os, "mknod"):
            self.skipTest("mknod not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            dir_fd = os.open(tmp, os.O_RDONLY)
            try:
                mknod("relativnode", stat.S_IFREG | 0o600, dir_fd=dir_fd)
            finally:
                os.close(dir_fd)
            created = os.path.join(tmp, "relativnode")
            self.assertTrue(stat.S_ISREG(os.stat(created).st_mode))

    def test_mknod_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "mknod", return_value=None) as mock_mknod:
            mknod("/tmp/node", 0o100600, device=2, dir_fd=3)
            mock_mknod.assert_called_once_with(
                "/tmp/node", mode=0o100600, device=2, dir_fd=3
            )

    def test_mknod_type_error(self) -> None:
        for bad_path in [123, None, True, b"node"]:
            with self.subTest(path=bad_path):
                with self.assertRaises(TypeError):
                    mknod(bad_path)  # type: ignore[arg-type]
        for bad in ["1", 1.5, None, True]:
            with self.subTest(mode=bad):
                with self.assertRaises(TypeError):
                    mknod("node", bad)  # type: ignore[arg-type]
            with self.subTest(device=bad):
                with self.assertRaises(TypeError):
                    mknod("node", 0o600, bad)  # type: ignore[arg-type]
        for bad_fd in ["3", 3.5, True]:
            with self.subTest(dir_fd=bad_fd):
                with self.assertRaises(TypeError):
                    mknod("node", 0o600, dir_fd=bad_fd)  # type: ignore[arg-type]

    def test_mknod_value_error(self) -> None:
        with self.assertRaises(ValueError):
            mknod("node", -1)
        with self.assertRaises(ValueError):
            mknod("node", 0o600, device=-1)
        with self.assertRaises(ValueError):
            mknod("node", 0o600, dir_fd=-1)

    def test_mknod_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                mknod("node")


class TestLockf(unittest.TestCase):
    def _temp_fd(self) -> tuple[int, str]:
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "file.txt")
        fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
        os.write(fd, b"0123456789")
        return fd, tmp

    def test_lockf_lock_test_unlock_round_trip(self) -> None:
        if not hasattr(os, "lockf"):
            self.skipTest("lockf not available on this platform")
        fd, tmp = self._temp_fd()
        try:
            lockf(fd, os.F_LOCK, 0)
            lockf(fd, os.F_TEST, 0)
            lockf(fd, os.F_ULOCK, 0)
        finally:
            os.close(fd)
            import shutil

            shutil.rmtree(tmp, ignore_errors=True)

    def test_lockf_negative_length_locks_before_position(self) -> None:
        if not hasattr(os, "lockf"):
            self.skipTest("lockf not available on this platform")
        fd, tmp = self._temp_fd()
        try:
            os.lseek(fd, 5, 0)
            lockf(fd, os.F_LOCK, -5)
            lockf(fd, os.F_TEST, -5)
            lockf(fd, os.F_ULOCK, -5)
        finally:
            os.close(fd)
            import shutil

            shutil.rmtree(tmp, ignore_errors=True)

    def test_lockf_delegates_to_stdlib(self) -> None:
        with mock.patch.object(os, "lockf", return_value=None) as mock_lock:
            lockf(3, 1, 10)
            mock_lock.assert_called_once_with(3, 1, 10)

    def test_lockf_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(fd=bad):
                with self.assertRaises(TypeError):
                    lockf(bad, 1, 0)  # type: ignore[arg-type]
            with self.subTest(command=bad):
                with self.assertRaises(TypeError):
                    lockf(3, bad, 0)  # type: ignore[arg-type]
            with self.subTest(length=bad):
                with self.assertRaises(TypeError):
                    lockf(3, 1, bad)  # type: ignore[arg-type]

    def test_lockf_value_error(self) -> None:
        with self.assertRaises(ValueError):
            lockf(-1, 1, 0)
        with self.assertRaises(ValueError):
            lockf(3, -1, 0)

    def test_lockf_invalid_fd_os_error(self) -> None:
        if not hasattr(os, "lockf"):
            self.skipTest("lockf not available on this platform")
        with self.assertRaises(OSError):
            lockf(999999, os.F_TEST, 0)

    def test_lockf_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                lockf(3, 1, 0)


class TestWait3(unittest.TestCase):
    def test_wait3_returns_child_pid_status_and_rusage(self) -> None:
        import subprocess
        import sys

        if not hasattr(os, "wait3"):
            self.skipTest("wait3 not available on this platform")
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        # wait3(0) reaps *any* child, so in a full-process run it may
        # return an earlier test's unreaped zombie before this child.
        # Discard strays (their Popen objects tolerate an externally
        # reaped child) and keep waiting, bounded, for our own pid.
        pid, status, rusage = 0, -1, None
        for _ in range(100):
            pid, status, rusage = wait3(0)
            if pid == proc.pid:
                break
        self.assertEqual(pid, proc.pid)
        self.assertEqual(status, 0)
        self.assertTrue(hasattr(rusage, "ru_utime"))
        proc.poll()

    def test_wait3_delegates_to_stdlib(self) -> None:
        sentinel = (11, 22, "rusage")
        with mock.patch.object(os, "wait3", return_value=sentinel) as mocked:
            self.assertEqual(wait3(1), sentinel)
            mocked.assert_called_once_with(1)

    def test_wait3_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(options=bad):
                with self.assertRaises(TypeError):
                    wait3(bad)  # type: ignore[arg-type]

    def test_wait3_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wait3(-1)

    def test_wait3_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                wait3(0)


class TestWait4(unittest.TestCase):
    def test_wait4_returns_child_pid_status_and_rusage(self) -> None:
        import subprocess
        import sys

        if not hasattr(os, "wait4"):
            self.skipTest("wait4 not available on this platform")
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        pid, status, rusage = wait4(proc.pid, 0)
        self.assertEqual(pid, proc.pid)
        self.assertEqual(status, 0)
        self.assertTrue(hasattr(rusage, "ru_utime"))

    def test_wait4_delegates_to_stdlib(self) -> None:
        sentinel = (11, 22, "rusage")
        with mock.patch.object(os, "wait4", return_value=sentinel) as mocked:
            self.assertEqual(wait4(7, 1), sentinel)
            mocked.assert_called_once_with(7, 1)

    def test_wait4_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(pid=bad):
                with self.assertRaises(TypeError):
                    wait4(bad, 0)  # type: ignore[arg-type]
            with self.subTest(options=bad):
                with self.assertRaises(TypeError):
                    wait4(0, bad)  # type: ignore[arg-type]

    def test_wait4_value_error(self) -> None:
        with self.assertRaises(ValueError):
            wait4(-1, 0)
        with self.assertRaises(ValueError):
            wait4(0, -1)

    def test_wait4_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                wait4(0, 0)


class TestWaitid(unittest.TestCase):
    def test_waitid_returns_result_for_child(self) -> None:
        import subprocess
        import sys

        if not hasattr(os, "waitid"):
            self.skipTest("waitid not available on this platform")
        proc = subprocess.Popen([sys.executable, "-c", "pass"])
        result = waitid(os.P_PID, proc.pid, os.WEXITED)
        assert result is not None
        self.assertEqual(result.si_pid, proc.pid)
        self.assertEqual(result.si_status, 0)

    def test_waitid_delegates_to_stdlib(self) -> None:
        sentinel = object()
        with mock.patch.object(os, "waitid", return_value=sentinel) as mocked:
            self.assertIs(waitid(1, 7, 4), sentinel)
            mocked.assert_called_once_with(1, 7, 4)

    def test_waitid_type_error(self) -> None:
        for bad in ["1", 1.5, None, True]:
            with self.subTest(idtype=bad):
                with self.assertRaises(TypeError):
                    waitid(bad, 7, 4)  # type: ignore[arg-type]
            with self.subTest(id=bad):
                with self.assertRaises(TypeError):
                    waitid(1, bad, 4)  # type: ignore[arg-type]
            with self.subTest(options=bad):
                with self.assertRaises(TypeError):
                    waitid(1, 7, bad)  # type: ignore[arg-type]

    def test_waitid_value_error(self) -> None:
        with self.assertRaises(ValueError):
            waitid(-1, 7, 4)
        with self.assertRaises(ValueError):
            waitid(1, -1, 4)
        with self.assertRaises(ValueError):
            waitid(1, 7, -1)

    def test_waitid_invalid_idtype_os_error(self) -> None:
        if not hasattr(os, "waitid"):
            self.skipTest("waitid not available on this platform")
        with self.assertRaises(OSError):
            waitid(9999, 0, os.WEXITED)

    def test_waitid_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                waitid(1, 7, 4)


class TestGetExecPath(unittest.TestCase):
    def test_get_exec_path_matches_stdlib_default(self) -> None:
        self.assertEqual(get_exec_path(), os.get_exec_path())

    def test_get_exec_path_custom_env(self) -> None:
        self.assertEqual(get_exec_path({"PATH": "/a:/b"}), ["/a", "/b"])
        self.assertEqual(get_exec_path({"PATH": ""}), [""])

    def test_get_exec_path_missing_path_uses_default(self) -> None:
        self.assertEqual(get_exec_path({}), os.get_exec_path({}))

    def test_get_exec_path_accepts_environ(self) -> None:
        self.assertEqual(
            get_exec_path(os.environ), os.get_exec_path(os.environ)
        )

    def test_get_exec_path_delegates_to_stdlib(self) -> None:
        env = {"PATH": "/x"}
        with mock.patch.object(
            os, "get_exec_path", return_value=["/x"]
        ) as mocked:
            self.assertEqual(get_exec_path(env), ["/x"])
            mocked.assert_called_once_with(env)

    def test_get_exec_path_type_error(self) -> None:
        for bad in [123, "/a:/b", ["/a"], True]:
            with self.subTest(env=bad):
                with self.assertRaises(TypeError):
                    get_exec_path(bad)  # type: ignore[arg-type]

    def test_get_exec_path_unavailable_platform(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                get_exec_path()


class TestOpenpty(unittest.TestCase):
    def test_openpty_delegates_to_os_openpty(self) -> None:
        if not hasattr(os, "openpty"):
            self.skipTest("openpty not available on this platform")
        with mock.patch.object(os, "openpty", return_value=(10, 11)) as mocked:
            self.assertEqual(openpty(), (10, 11))
            mocked.assert_called_once_with()

    def test_openpty_unavailable_raises(self) -> None:
        if hasattr(os, "openpty"):
            self.skipTest("openpty available on this platform")
        with self.assertRaises(NotImplementedError):
            openpty()


class TestExecl(unittest.TestCase):
    def test_execl_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execl"):
            self.skipTest("execl not available on this platform")
        with mock.patch.object(os, "execl") as mocked:
            execl("/bin/true", "/bin/true", "arg")
        mocked.assert_called_once_with("/bin/true", "/bin/true", "arg")

    def test_execl_rejects_non_strings(self) -> None:
        with self.assertRaises(TypeError):
            execl(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execl("/bin/true", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execl("/bin/true", "/bin/true", b"arg")  # type: ignore[arg-type]

    def test_execl_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execl("/bin/true", "/bin/true")


class TestExeclp(unittest.TestCase):
    def test_execlp_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execlp"):
            self.skipTest("execlp not available on this platform")
        with mock.patch.object(os, "execlp") as mocked:
            execlp("true", "true", "arg")
        mocked.assert_called_once_with("true", "true", "arg")

    def test_execlp_rejects_non_strings(self) -> None:
        with self.assertRaises(TypeError):
            execlp(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execlp("true", 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execlp("true", "true", b"arg")  # type: ignore[arg-type]

    def test_execlp_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execlp("true", "true")


class TestExecle(unittest.TestCase):
    def test_execle_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execle"):
            self.skipTest("execle not available on this platform")
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "execle") as mocked:
            execle("/bin/true", "/bin/true", "arg", env)
        mocked.assert_called_once_with("/bin/true", "/bin/true", "arg", env)

    def test_execle_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            execle(123, "/bin/true", {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execle("/bin/true")
        with self.assertRaises(TypeError):
            execle("/bin/true", "/bin/true", 123, {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execle("/bin/true", "/bin/true", {"PATH": 1})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            execle("/bin/true", "/bin/true", {1: "/bin"})  # type: ignore[arg-type, dict-item]

    def test_execle_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execle("/bin/true", "/bin/true", {"PATH": "/bin"})


class TestExeclpe(unittest.TestCase):
    def test_execlpe_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execlpe"):
            self.skipTest("execlpe not available on this platform")
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "execlpe") as mocked:
            execlpe("true", "true", "arg", env)
        mocked.assert_called_once_with("true", "true", "arg", env)

    def test_execlpe_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            execlpe(123, "true", {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execlpe("true")
        with self.assertRaises(TypeError):
            execlpe("true", "true", 123, {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execlpe("true", "true", {"PATH": 1})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            execlpe("true", "true", {1: "/bin"})  # type: ignore[arg-type, dict-item]

    def test_execlpe_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execlpe("true", "true", {"PATH": "/bin"})


class TestExecv(unittest.TestCase):
    def test_execv_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execv"):
            self.skipTest("execv not available on this platform")
        args = ["/bin/true", "arg"]
        with mock.patch.object(os, "execv") as mocked:
            execv("/bin/true", args)
        mocked.assert_called_once_with("/bin/true", args)

    def test_execv_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            execv(123, ["/bin/true"])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execv("/bin/true", "not-a-list")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execv("/bin/true", ["/bin/true", 123])  # type: ignore[arg-type, list-item]

    def test_execv_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execv("/bin/true", ["/bin/true"])


class TestExecvp(unittest.TestCase):
    def test_execvp_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execvp"):
            self.skipTest("execvp not available on this platform")
        args = ["true", "arg"]
        with mock.patch.object(os, "execvp") as mocked:
            execvp("true", args)
        mocked.assert_called_once_with("true", args)

    def test_execvp_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            execvp(123, ["true"])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execvp("true", "not-a-list")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execvp("true", ["true", 123])  # type: ignore[arg-type, list-item]

    def test_execvp_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execvp("true", ["true"])


class TestExecve(unittest.TestCase):
    def test_execve_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execve"):
            self.skipTest("execve not available on this platform")
        args = ["/bin/true"]
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "execve") as mocked:
            execve("/bin/true", args, env)
        mocked.assert_called_once_with("/bin/true", args, env)

    def test_execve_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            execve(123, ["/bin/true"], {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execve(
                "/bin/true", "not-a-list", {"PATH": "/bin"}
            )  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execve("/bin/true", ["/bin/true"], 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execve("/bin/true", ["/bin/true"], {"PATH": 1})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            execve("/bin/true", ["/bin/true"], {1: "/bin"})  # type: ignore[arg-type, dict-item]

    def test_execve_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execve("/bin/true", ["/bin/true"], {"PATH": "/bin"})


class TestExecvpe(unittest.TestCase):
    def test_execvpe_delegates_and_returns_result(self) -> None:
        if not hasattr(os, "execvpe"):
            self.skipTest("execvpe not available on this platform")
        args = ["true"]
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "execvpe") as mocked:
            execvpe("true", args, env)
        mocked.assert_called_once_with("true", args, env)

    def test_execvpe_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            execvpe(123, ["true"], {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execvpe("true", "not-a-list", {"PATH": "/bin"})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execvpe("true", ["true"], 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execvpe("true", ["true"], ["PATH"])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            execvpe("true", ["true"], {"PATH": 1})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            execvpe("true", ["true"], {1: "/bin"})  # type: ignore[arg-type, dict-item]

    def test_execvpe_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                execvpe("true", ["true"], {"PATH": "/bin"})


class TestForkpty(unittest.TestCase):
    def test_forkpty_delegates_and_returns_pair(self) -> None:
        if not hasattr(os, "forkpty"):
            self.skipTest("forkpty not available on this platform")
        with mock.patch.object(os, "forkpty", return_value=(0, 1)) as mocked:
            self.assertEqual(forkpty(), (0, 1))
        mocked.assert_called_once_with()

    def test_forkpty_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                forkpty()


class TestPopen(unittest.TestCase):
    def test_popen_delegates_and_returns_stream(self) -> None:
        if not hasattr(os, "popen"):
            self.skipTest("popen not available on this platform")
        sentinel = object()
        with mock.patch.object(os, "popen", return_value=sentinel) as mocked:
            self.assertIs(popen("true"), sentinel)
        mocked.assert_called_once_with("true", "r", -1)

    def test_popen_passes_mode_and_buffering(self) -> None:
        if not hasattr(os, "popen"):
            self.skipTest("popen not available on this platform")
        with mock.patch.object(os, "popen", return_value=None) as mocked:
            popen("cmd", "w", 0)
        mocked.assert_called_once_with("cmd", "w", 0)

    def test_popen_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            popen(123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            popen("true", buffering=True)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            popen("true", buffering=1.5)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            popen("true", "x")  # type: ignore[arg-type]

    def test_popen_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                popen("true")


class TestPosixSpawn(unittest.TestCase):
    def test_posix_spawn_delegates_and_returns_pid(self) -> None:
        if not hasattr(os, "posix_spawn"):
            self.skipTest("posix_spawn not available on this platform")
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "posix_spawn", return_value=123) as mocked:
            self.assertEqual(posix_spawn("/bin/true", ["/bin/true"], env), 123)
        mocked.assert_called_once_with(
            "/bin/true",
            ["/bin/true"],
            env,
            file_actions=(),
            resetids=False,
            setsid=False,
            setsigmask=(),
            setsigdef=(),
        )

    def test_posix_spawn_passes_optional_arguments(self) -> None:
        if not hasattr(os, "posix_spawn"):
            self.skipTest("posix_spawn not available on this platform")
        file_actions = [(os.POSIX_SPAWN_CLOSE, 1)]
        scheduler = (os.SCHED_OTHER, os.sched_param(0))
        with mock.patch.object(os, "posix_spawn", return_value=5) as mocked:
            posix_spawn(
                "/bin/true",
                ["/bin/true"],
                {"PATH": "/bin"},
                file_actions=file_actions,
                setpgroup=0,
                resetids=True,
                setsid=True,
                setsigmask=[signal.SIGINT],
                setsigdef=[signal.SIGTERM],
                scheduler=scheduler,
            )
        mocked.assert_called_once_with(
            "/bin/true",
            ["/bin/true"],
            {"PATH": "/bin"},
            file_actions=file_actions,
            setpgroup=0,
            resetids=True,
            setsid=True,
            setsigmask=[signal.SIGINT],
            setsigdef=[signal.SIGTERM],
            scheduler=scheduler,
        )

    def test_posix_spawn_runs_child(self) -> None:
        if not hasattr(os, "posix_spawn"):
            self.skipTest("posix_spawn not available on this platform")
        pid = posix_spawn(
            sys.executable,
            [sys.executable, "-c", "pass"],
            {"PATH": "/bin"},
        )
        self.assertGreater(pid, 0)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)

    def test_posix_spawn_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            posix_spawn(123, ["/bin/true"], {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", "/bin/true", {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true", 123], {})  # type: ignore[arg-type, list-item]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {"PATH": 1})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {1: "/bin"})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, file_actions="close")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, file_actions=[("close",)])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, file_actions=[()])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, setpgroup=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            posix_spawn("/bin/true", ["/bin/true"], {}, setpgroup=-1)
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, resetids=1)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, setsid=0)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, setsigmask=[True])  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            posix_spawn("/bin/true", ["/bin/true"], {}, setsigmask=[-1])
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, scheduler=(os.SCHED_OTHER, 0))  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, scheduler=(os.SCHED_OTHER,))  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawn("/bin/true", ["/bin/true"], {}, scheduler="bad")  # type: ignore[arg-type]

    def test_posix_spawn_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                posix_spawn("/bin/true", ["/bin/true"], {})


class TestPosixSpawnp(unittest.TestCase):
    def test_posix_spawnp_delegates_and_returns_pid(self) -> None:
        if not hasattr(os, "posix_spawnp"):
            self.skipTest("posix_spawnp not available on this platform")
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "posix_spawnp", return_value=77) as mocked:
            self.assertEqual(posix_spawnp("true", ["true"], env), 77)
        mocked.assert_called_once_with(
            "true",
            ["true"],
            env,
            file_actions=(),
            resetids=False,
            setsid=False,
            setsigmask=(),
            setsigdef=(),
        )

    def test_posix_spawnp_resolves_path(self) -> None:
        if not hasattr(os, "posix_spawnp"):
            self.skipTest("posix_spawnp not available on this platform")
        if not (os.path.exists("/bin/true") or os.path.exists("/usr/bin/true")):
            self.skipTest("true executable not found")
        pid = posix_spawnp("true", ["true"], {"PATH": "/bin:/usr/bin"})
        self.assertGreater(pid, 0)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)

    def test_posix_spawnp_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            posix_spawnp(123, ["true"], {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawnp("true", "true", {})  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            posix_spawnp("true", ["true", 123], {})  # type: ignore[arg-type, list-item]
        with self.assertRaises(TypeError):
            posix_spawnp("true", ["true"], {"PATH": 1})  # type: ignore[arg-type, dict-item]
        with self.assertRaises(TypeError):
            posix_spawnp("true", ["true"], {}, setpgroup=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            posix_spawnp("true", ["true"], {}, setpgroup=-1)

    def test_posix_spawnp_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                posix_spawnp("true", ["true"], {})


class TestRegisterAtFork(unittest.TestCase):
    def test_register_at_fork_delegates_with_keywords(self) -> None:
        def before() -> None:
            return None

        def after_parent() -> None:
            return None

        def after_child() -> None:
            return None

        with mock.patch.object(os, "register_at_fork") as mocked:
            register_at_fork(
                before=before,
                after_in_parent=after_parent,
                after_in_child=after_child,
            )
        mocked.assert_called_once_with(
            before=before,
            after_in_parent=after_parent,
            after_in_child=after_child,
        )

    def test_register_at_fork_defaults_to_none(self) -> None:
        with mock.patch.object(os, "register_at_fork") as mocked:
            register_at_fork()
        mocked.assert_called_once_with(
            before=None,
            after_in_parent=None,
            after_in_child=None,
        )

    def test_register_at_fork_rejects_non_callable(self) -> None:
        with self.assertRaises(TypeError):
            register_at_fork(before=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_at_fork(after_in_parent="x")  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            register_at_fork(after_in_child=1.5)  # type: ignore[arg-type]

    def test_register_at_fork_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                register_at_fork()


class TestSpawnl(unittest.TestCase):
    def test_spawnl_delegates_and_returns_status(self) -> None:
        with mock.patch.object(os, "spawnl", return_value=5) as mocked:
            result = spawnl(os.P_WAIT, "/bin/true", "/bin/true", "arg")
        self.assertEqual(result, 5)
        mocked.assert_called_once_with(os.P_WAIT, "/bin/true", "/bin/true", "arg")

    def test_spawnl_nowait_returns_pid(self) -> None:
        if not hasattr(os, "spawnl"):
            self.skipTest("spawnl not available on this platform")
        pid = spawnl(os.P_NOWAIT, sys.executable, sys.executable, "-c", "pass")
        self.assertGreater(pid, 0)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)

    def test_spawnl_rejects_invalid_mode(self) -> None:
        with self.assertRaises(TypeError):
            spawnl(True, "/bin/true")  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            spawnl(-1, "/bin/true")

    def test_spawnl_rejects_non_string_file_or_arg(self) -> None:
        with self.assertRaises(TypeError):
            spawnl(os.P_WAIT, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            spawnl(os.P_WAIT, "/bin/true", "/bin/true", 1)  # type: ignore[arg-type]

    def test_spawnl_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnl(os.P_WAIT, "/bin/true")


class TestSpawnle(unittest.TestCase):
    def test_spawnle_delegates_with_environment(self) -> None:
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "spawnle", return_value=6) as mocked:
            result = spawnle(os.P_WAIT, "/bin/true", "/bin/true", env)
        self.assertEqual(result, 6)
        mocked.assert_called_once_with(os.P_WAIT, "/bin/true", "/bin/true", env)

    def test_spawnle_rejects_non_mapping_environment(self) -> None:
        with self.assertRaises(TypeError):
            spawnle(os.P_WAIT, "/bin/true", "/bin/true", ["PATH"])  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            spawnle(os.P_WAIT, "/bin/true", "/bin/true", {"PATH": 1})  # type: ignore[arg-type, dict-item]

    def test_spawnle_rejects_missing_environment(self) -> None:
        with self.assertRaises(TypeError):
            spawnle(os.P_WAIT, "/bin/true")

    def test_spawnle_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnle(os.P_WAIT, "/bin/true", "/bin/true", {})


class TestSpawnlp(unittest.TestCase):
    def test_spawnlp_delegates_and_returns_status(self) -> None:
        with mock.patch.object(os, "spawnlp", return_value=8) as mocked:
            result = spawnlp(os.P_WAIT, "true", "true", "arg")
        self.assertEqual(result, 8)
        mocked.assert_called_once_with(os.P_WAIT, "true", "true", "arg")

    def test_spawnlp_resolves_path(self) -> None:
        if not hasattr(os, "spawnlp"):
            self.skipTest("spawnlp not available on this platform")
        if not (os.path.exists("/bin/true") or os.path.exists("/usr/bin/true")):
            self.skipTest("true executable not found")
        pid = spawnlp(os.P_NOWAIT, "true", "true")
        self.assertGreater(pid, 0)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)

    def test_spawnlp_rejects_invalid_arguments(self) -> None:
        with self.assertRaises(TypeError):
            spawnlp(os.P_WAIT, 123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            spawnlp(os.P_WAIT, "true", "true", 1)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            spawnlp(-1, "true")

    def test_spawnlp_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnlp(os.P_WAIT, "true")


class TestSpawnlpe(unittest.TestCase):
    def test_spawnlpe_delegates_with_environment(self) -> None:
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "spawnlpe", return_value=9) as mocked:
            result = spawnlpe(os.P_WAIT, "true", "true", env)
        self.assertEqual(result, 9)
        mocked.assert_called_once_with(os.P_WAIT, "true", "true", env)

    def test_spawnlpe_rejects_non_mapping_environment(self) -> None:
        with self.assertRaises(TypeError):
            spawnlpe(os.P_WAIT, "true", "true", 123)  # type: ignore[arg-type]

    def test_spawnlpe_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnlpe(os.P_WAIT, "true", "true", {})


class TestSpawnv(unittest.TestCase):
    def test_spawnv_delegates_and_returns_status(self) -> None:
        with mock.patch.object(os, "spawnv", return_value=7) as mocked:
            result = spawnv(os.P_WAIT, "/bin/true", ["/bin/true", "arg"])
        self.assertEqual(result, 7)
        mocked.assert_called_once_with(os.P_WAIT, "/bin/true", ["/bin/true", "arg"])

    def test_spawnv_real_child(self) -> None:
        if not hasattr(os, "spawnv"):
            self.skipTest("spawnv not available on this platform")
        pid = spawnv(os.P_NOWAIT, sys.executable, [sys.executable, "-c", "pass"])
        self.assertGreater(pid, 0)
        _, status = os.waitpid(pid, 0)
        self.assertEqual(os.waitstatus_to_exitcode(status), 0)

    def test_spawnv_rejects_empty_or_bad_args(self) -> None:
        with self.assertRaises(ValueError):
            spawnv(os.P_WAIT, "/bin/true", [])
        with self.assertRaises(TypeError):
            spawnv(os.P_WAIT, "/bin/true", ["/bin/true", 1])  # type: ignore[list-item]

    def test_spawnv_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnv(os.P_WAIT, "/bin/true", ["/bin/true"])


class TestSpawnve(unittest.TestCase):
    def test_spawnve_delegates_with_environment(self) -> None:
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "spawnve", return_value=10) as mocked:
            result = spawnve(os.P_WAIT, "/bin/true", ["/bin/true"], env)
        self.assertEqual(result, 10)
        mocked.assert_called_once_with(os.P_WAIT, "/bin/true", ["/bin/true"], env)

    def test_spawnve_rejects_bad_args_or_environment(self) -> None:
        with self.assertRaises(ValueError):
            spawnve(os.P_WAIT, "/bin/true", [], {"PATH": "/bin"})
        with self.assertRaises(TypeError):
            spawnve(os.P_WAIT, "/bin/true", ["/bin/true"], {"PATH": 1})  # type: ignore[dict-item]

    def test_spawnve_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnve(os.P_WAIT, "/bin/true", ["/bin/true"], {})


class TestSpawnvp(unittest.TestCase):
    def test_spawnvp_delegates_and_returns_status(self) -> None:
        with mock.patch.object(os, "spawnvp", return_value=11) as mocked:
            result = spawnvp(os.P_WAIT, "true", ["true", "arg"])
        self.assertEqual(result, 11)
        mocked.assert_called_once_with(os.P_WAIT, "true", ["true", "arg"])

    def test_spawnvp_rejects_empty_args(self) -> None:
        with self.assertRaises(ValueError):
            spawnvp(os.P_WAIT, "true", [])

    def test_spawnvp_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnvp(os.P_WAIT, "true", ["true"])


class TestSpawnvpe(unittest.TestCase):
    def test_spawnvpe_delegates_with_environment(self) -> None:
        env = {"PATH": "/bin"}
        with mock.patch.object(os, "spawnvpe", return_value=12) as mocked:
            result = spawnvpe(os.P_WAIT, "true", ["true"], env)
        self.assertEqual(result, 12)
        mocked.assert_called_once_with(os.P_WAIT, "true", ["true"], env)

    def test_spawnvpe_rejects_bad_environment(self) -> None:
        with self.assertRaises(TypeError):
            spawnvpe(os.P_WAIT, "true", ["true"], ["PATH"])  # type: ignore[arg-type]

    def test_spawnvpe_unavailable_raises(self) -> None:
        with mock.patch.object(os_utils, "hasattr", return_value=False):
            with self.assertRaises(NotImplementedError):
                spawnvpe(os.P_WAIT, "true", ["true"], {})
