import os
import shutil

from onecode import Env
from onecode.cli.create import create
from tests.utils.app import _clean_folder, _generate_app_name, run_project


def _set_run(app_dir: str, body: str) -> None:
    with open(os.path.join(app_dir, 'main.py'), 'w') as f:
        f.write(f"""import onecode


def run():
{body}


if __name__ == "__main__":
    onecode.main(run)
""")


def test_default_data_path():
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    app_dir = create(tmp, app_name, cli=False)
    app_data = os.path.join(app_dir, 'data')

    _set_run(app_dir, """
    with open("stdout.txt", 'w') as f:
        f.write(onecode.Project().data_root)
""")

    run_project(app_dir)

    with open(os.path.join(app_dir, 'stdout.txt')) as f:
        assert f.read() == app_data

    shutil.rmtree(app_dir)


def test_env_data_path():
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    app_dir = create(tmp, app_name, cli=False)
    app_data = os.path.join(app_dir, 'data')

    _set_run(app_dir, """
    with open("stdout.txt", 'w') as f:
        f.write(onecode.Project().data_root)
""")

    os.environ[Env.ONECODE_PROJECT_DATA] = app_data
    run_project(app_dir)

    with open(os.path.join(app_dir, 'stdout.txt')) as f:
        assert f.read() == app_data

    shutil.rmtree(app_dir)


def test_output_multiprocess():
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    app_dir = create(tmp, app_name, cli=False)
    app_data = os.path.join(app_dir, 'data')

    with open(os.path.join(app_dir, 'utils.py'), 'w') as f:
        f.write("""
import onecode


def write_output(data):
    onecode.Project().write_output({data: '0'})
    """)

    with open(os.path.join(app_dir, 'main.py'), 'w') as f:
        f.write("""
import multiprocessing
from utils import write_output
import onecode


def _process_class():
    # Fork from this multi-threaded pytest process warns, and can deadlock.
    # Linux 3.14's fork server also keeps ONECODE_PROJECT_DATA from the first
    # worker. Spawn starts a fresh interpreter with the current environment.
    # Windows and macOS already default to spawn; a second spawn context drops
    # workers there, so those platforms keep Process.
    ctx = multiprocessing.get_context()
    if type(ctx).__name__ == "SpawnContext":
        return multiprocessing.Process
    return multiprocessing.get_context("spawn").Process


def run():
    names = ['b', 'a', 'c'] * 10
    procs = []
    Process = _process_class()

    for name in names:
        proc = Process(target=write_output, args=(name,))
        procs.append(proc)
        proc.start()

    for proc in procs:
        proc.join()
        if proc.exitcode:
            raise RuntimeError(f"worker exited with {proc.exitcode}")


if __name__ == "__main__":
    onecode.main(run)
    """)

    os.environ[Env.ONECODE_PROJECT_DATA] = app_data
    run_project(app_dir)

    with open(os.path.join(app_data, 'outputs', 'MANIFEST.txt')) as f:
        data = f.read()

    assert data.count('a') == 10
    assert data.count('b') == 10
    assert data.count('c') == 10
    assert data.count('0') == 30

    shutil.rmtree(app_dir)


def test_manifest_cleaning():
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    app_dir = create(tmp, app_name, cli=False)
    app_data = os.path.join(app_dir, 'data')

    with open(os.path.join(app_dir, 'utils.py'), 'w') as f:
        f.write("""
import onecode


def write_output(data):
    onecode.Project().write_output({data: '0'})
    """)

    with open(os.path.join(app_dir, 'main.py'), 'w') as f:
        f.write("""
import multiprocessing
from utils import write_output
import onecode


def _process_class():
    # Fork from this multi-threaded pytest process warns, and can deadlock.
    # Linux 3.14's fork server also keeps ONECODE_PROJECT_DATA from the first
    # worker. Spawn starts a fresh interpreter with the current environment.
    # Windows and macOS already default to spawn; a second spawn context drops
    # workers there, so those platforms keep Process.
    ctx = multiprocessing.get_context()
    if type(ctx).__name__ == "SpawnContext":
        return multiprocessing.Process
    return multiprocessing.get_context("spawn").Process


def run():
    names = ['b', 'a', 'c'] * 10
    procs = []
    Process = _process_class()

    for name in names:
        proc = Process(target=write_output, args=(name,))
        procs.append(proc)
        proc.start()

    for proc in procs:
        proc.join()
        if proc.exitcode:
            raise RuntimeError(f"worker exited with {proc.exitcode}")


if __name__ == "__main__":
    onecode.main(run)
    """)

    os.environ[Env.ONECODE_PROJECT_DATA] = app_data
    run_project(app_dir)
    run_project(app_dir)
    run_project(app_dir)

    with open(os.path.join(app_data, 'outputs', 'MANIFEST.txt')) as f:
        data = f.read()

    assert data.count('a') == 10
    assert data.count('b') == 10
    assert data.count('c') == 10
    assert data.count('0') == 30

    shutil.rmtree(app_dir)
