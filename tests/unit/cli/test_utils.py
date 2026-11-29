import os

import pytest

from onecode import Mode, Project
from onecode.cli import process, process_call_graph
from onecode.cli.utils import ExtractionError, extract_calls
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


def test_process_names():
    # `from onecode import FileFilter` then `FileFilter.CSV`, as the docs write it, and `os`
    Project().mode = Mode.EXTRACT_ALL

    params = process([
        {
            'func': 'onecode.file_input',
            'loc': "onecode.file_input('a', 'a.csv', types=[FileFilter.CSV])",
        },
        {
            'func': 'onecode.file_input',
            'loc': "onecode.file_input('b', 'b.zip', types=[onecode.FileFilter.ZIP])",
        },
        {
            'func': 'onecode.text_input',
            'loc': "onecode.text_input('c', os.path.join('inputs', 'c.txt'))",
        },
    ])

    assert params['a']['types'] == [('CSV', '.csv')]
    assert params['b']['types'] == [('ZIP', '.zip .gz .tar.gz .7z')]
    assert params['c']['value'] == os.path.join('inputs', 'c.txt')


def test_process_reports_every_failure():
    Project().mode = Mode.EXTRACT

    with pytest.raises(ExtractionError) as excinfo:
        process([
            {'func': 'onecode.slider', 'loc': "onecode.slider('x', x)"},
            {'func': 'onecode.slider', 'loc': "onecode.slider('y', 0.5)"},
            {'func': 'onecode.file_input', 'loc': "onecode.file_input('f', 'a.csv', types=[CSV])"},
        ])

    assert [code for code, _ in excinfo.value.failures] == [
        "onecode.slider('x', x)",
        "onecode.file_input('f', 'a.csv', types=[CSV])",
    ]
    assert str(excinfo.value).splitlines()[1:] == [
        "  onecode.slider('x', x): NameError: name 'x' is not defined",
        "  onecode.file_input('f', 'a.csv', types=[CSV]): NameError: name 'CSV' is not defined",
    ]
    assert str(excinfo.value).startswith("2 input elements could not be read.")
    assert isinstance(excinfo.value, RuntimeError)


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
