import json
import os

import pytest

from onecode import Mode, Project
from onecode.cli.create import create
from tests.utils.app import _clean_folder, _generate_app_name, run_project


def _create_app(body: str = None):
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    app_dir = create(tmp, app_name, cli=False)

    if body is not None:
        with open(os.path.join(app_dir, 'main.py'), 'w') as f:
            f.write(f"""import onecode


def run():
{body}


if __name__ == "__main__":
    onecode.main(run)
""")

    return app_folder, app_dir


def test_skeleton_execution(capsys):
    app_folder, app_dir = _create_app()

    manifest = run_project(app_dir)

    assert "[INFO] main.py:6 - Hello World!" in capsys.readouterr().out
    assert manifest == os.path.join(app_dir, 'data', 'outputs', 'MANIFEST.txt')
    assert Project().mode == Mode.EXECUTE
    assert Project().data == {"name": "World"}

    _clean_folder(app_folder)


def test_execution_with_params():
    app_folder, app_dir = _create_app("""
    x = onecode.slider("my_var", 12.3, min=12, max=16, step=0.1)

    with open("stdout.txt", 'w') as f:
        f.write(f"Run with {x}")
""")

    run_project(app_dir)
    with open(os.path.join(app_dir, 'stdout.txt')) as f:
        assert f.read() == "Run with 12.3"

    with open(os.path.join(app_dir, 'params.json'), 'w') as f:
        json.dump({"my_var": 15.6}, f)

    run_project(app_dir, ["params.json"])
    with open(os.path.join(app_dir, 'stdout.txt')) as f:
        assert f.read() == "Run with 15.6"

    assert Project().mode == Mode.LOAD_THEN_EXECUTE

    _clean_folder(app_folder)


def test_execution_with_local_modules():
    app_folder, app_dir = _create_app("""
    from helpers import shout
    from pkg.text import repeat

    with open("stdout.txt", 'w') as f:
        f.write(repeat(shout(onecode.text_input("word", "hi")), 2))
""")

    with open(os.path.join(app_dir, 'helpers.py'), 'w') as f:
        f.write("def shout(x):\n    return x.upper()\n")

    os.makedirs(os.path.join(app_dir, 'pkg'))
    with open(os.path.join(app_dir, 'pkg', '__init__.py'), 'w') as f:
        f.write("")
    with open(os.path.join(app_dir, 'pkg', 'text.py'), 'w') as f:
        f.write("def repeat(x, n):\n    return ' '.join([x] * n)\n")

    run_project(app_dir)

    with open(os.path.join(app_dir, 'stdout.txt')) as f:
        assert f.read() == "HI HI"

    _clean_folder(app_folder)


def test_execution_missing_params_file():
    app_folder, app_dir = _create_app()

    with pytest.raises(FileNotFoundError) as excinfo:
        run_project(app_dir, ["missing.json"])

    assert str(excinfo.value) == "Input parameters file missing.json does not exist"

    _clean_folder(app_folder)


def test_execution_flow_option_removed():
    app_folder, app_dir = _create_app()

    with pytest.raises(SystemExit):
        run_project(app_dir, ["--flow", "my_flow"])

    _clean_folder(app_folder)
