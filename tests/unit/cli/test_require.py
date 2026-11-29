import os

from datatest import working_directory

from onecode import get_requirements, write_requirements
from onecode.cli.require import require

APP_MODULES = os.path.join('..', '..', 'data', 'app_modules')


@working_directory(__file__)
def test_write_requirements(tmp_path):
    req_file = os.path.join(tmp_path, 'requirements.txt')

    write_requirements(req_file, APP_MODULES, specify_version=False)

    with open(req_file) as f:
        modules = f.readlines()

    # modules imported but never used (sklearn) are not reported
    assert set(modules) == {
        'matplotlib\n',
        'onecode\n',
        'pandas\n',
    }


@working_directory(__file__)
def test_require_requirements_file(tmp_path):
    req_file = os.path.join(tmp_path, 'requirements.txt')

    assert require(APP_MODULES, req_file) is None
    assert os.path.isfile(req_file)


def test_require_uv_project(tmp_path):
    (tmp_path / 'main.py').write_text(
        'import pandas\nimport onecode\n\n\ndef run():\n'
        '    onecode.Logger.info(pandas.DataFrame())\n'
    )
    (tmp_path / 'pyproject.toml').write_text('[project]\nname = "app"\nversion = "0.1.0"\n')

    command = require(str(tmp_path), str(tmp_path / 'requirements.txt'))

    assert command == "uv add onecode pandas"
    assert not (tmp_path / 'requirements.txt').exists()


def test_require_pyproject_without_project_table(tmp_path):
    (tmp_path / 'main.py').write_text(
        'import onecode\n\n\ndef run():\n    onecode.Logger.info("hello")\n'
    )
    (tmp_path / 'pyproject.toml').write_text('[tool.ruff]\nline-length = 100\n')

    assert require(str(tmp_path), str(tmp_path / 'requirements.txt')) is None
    assert (tmp_path / 'requirements.txt').read_text() == 'onecode\n'
    assert get_requirements(str(tmp_path)) == ['onecode']
