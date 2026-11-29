import os

import pytest
from datatest import working_directory

from onecode import get_call_graph_entry_files


@working_directory(__file__)
def test_get_call_graph_entry_files_app():
    project_path = os.path.join('..', '..', 'data', 'app')

    assert get_call_graph_entry_files(project_path) == [
        os.path.abspath(os.path.join(project_path, 'main.py'))
    ]


def test_get_call_graph_entry_files_missing_main(tmp_path):
    with pytest.raises(FileNotFoundError, match='main.py not found'):
        get_call_graph_entry_files(str(tmp_path))


def test_get_call_graph_entry_files_v1_project(tmp_path):
    (tmp_path / 'main.py').write_text('print("hello")\n')
    (tmp_path / '.onecode.json').write_text('[]\n')

    with pytest.raises(RuntimeError, match='1.x project: pin onecode<2'):
        get_call_graph_entry_files(str(tmp_path))
