import os

import pytest

from onecode.cli.create import create, onecode_requirement
from tests.utils.app import _clean_folder, _generate_app_name


def test_create_success():
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    path = create(tmp, app_name, cli=False)

    assert path == os.path.join(tmp, app_folder)
    files = sorted(
        os.path.relpath(os.path.join(root, f), path)
        for root, _, names in os.walk(path) for f in names
    )
    assert files == sorted([
        '.gitignore',
        'LICENSE',
        'README.md',
        'main.py',
        'requirements.txt',
        os.path.join('data', 'README.md'),
    ])

    with open(os.path.join(path, 'README.md')) as f:
        assert f.readline() == f'# {app_name}\n'

    with open(os.path.join(path, 'requirements.txt')) as f:
        assert f.read() == f'{onecode_requirement()}\n'

    with open(os.path.join(path, 'main.py')) as f:
        main_py = f.read()

    assert 'def run():' in main_py
    assert 'onecode.main(run)' in main_py

    _clean_folder(app_folder)


@pytest.mark.parametrize('version, requirement', [
    ('2.0.0', 'onecode>=2,<3'),
    ('2.1', 'onecode>=2,<3'),
    ('2.0.0rc1', 'onecode>=2.0.0rc1,<3'),
    ('2.1.0b2', 'onecode>=2.1.0b2,<3'),
    ('2.1.0.dev1', 'onecode>=2.1.0.dev1,<3'),
])
def test_requirement_names_a_pre_release(version, requirement):
    assert onecode_requirement(version) == requirement


def test_create_failure_existing_app():
    app_name, app_folder = _generate_app_name()

    tmp = _clean_folder(app_folder)
    create(tmp, app_name, cli=False)

    with pytest.raises(FileExistsError) as excinfo:
        create(tmp, app_name, cli=False)

    assert \
        f"A file or a directory with the path {os.path.join(tmp, app_folder)} already exists" == \
        str(excinfo.value)

    _clean_folder(app_folder)


def test_create_failure_empty_name(tmp_path):
    with pytest.raises(ValueError) as excinfo:
        create(str(tmp_path), '  ', cli=False)

    assert 'Empty project name' == str(excinfo.value)


def test_create_failure_cli(tmp_path):
    with pytest.raises(SystemExit):
        create(str(tmp_path), '')
