import os

import pytest

from onecode import Mode, Project
from onecode.cli import process, process_call_graph
from onecode.cli.utils import extract_calls
from onecode.pycg.utils import to_mod_name


def test_extract_calls_windows_style_keys():
    graph = {
        'main.run': [
            {
                'normed': 'steps\\sliders.xx',
                'code': 'xx()',
            }
        ],
        'steps\\sliders.xx': [
            {
                'normed': 'onecode.slider',
                'code': "onecode.slider('My slider\"1', 0.5, max=6)",
            }
        ],
    }

    calls = []
    extract_calls('main.run', graph, calls)

    assert calls == [
        {'func': 'onecode.slider', 'loc': "onecode.slider('My slider\"1', 0.5, max=6)"}
    ]


def test_module_names_are_dotted_on_windows(monkeypatch):
    # relpath() gives `steps\analysis.py` on Windows: relative imports in `steps` resolve
    # from the dotted name
    monkeypatch.setattr(os, "sep", "\\")
    assert to_mod_name("steps\\analysis.py") == "steps.analysis"
    assert to_mod_name("steps/analysis.py") == "steps.analysis"


def test_extract_calls_recursion():
    graph = {
        'main.run': [
            {'normed': 'helpers.loop', 'code': 'loop()'},
            {'normed': 'helpers.loop', 'code': 'loop()'},
        ],
        'helpers.loop': [
            {'normed': 'onecode.slider', 'code': "onecode.slider('x', 0.5)"},
            {'normed': 'helpers.loop', 'code': 'loop()'},
        ],
    }

    calls = []
    extract_calls('main.run', graph, calls)

    assert calls == [{'func': 'onecode.slider', 'loc': "onecode.slider('x', 0.5)"}]


def test_process_skips_outputs():
    Project().mode = Mode.EXTRACT

    assert process([
        {'func': 'onecode.slider', 'loc': "onecode.slider('x', 0.5)"},
        {'func': 'onecode.file_output', 'loc': "onecode.file_output('y', 'y.txt')"},
    ]) == {'x': 0.5}


def test_missing_main(tmp_path):
    with pytest.raises(FileNotFoundError) as excinfo:
        process_call_graph(str(tmp_path))

    assert f"main.py not found in {tmp_path}" == str(excinfo.value)


def test_v1_project():
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'v1_project')

    with pytest.raises(RuntimeError) as excinfo:
        process_call_graph(path)

    assert str(excinfo.value) == (
        f"1.x project: pin onecode<2 (.onecode.json found in {os.path.abspath(path)})"
    )
