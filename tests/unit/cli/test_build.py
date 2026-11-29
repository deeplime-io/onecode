import json
import os

import pytest
from datatest import working_directory

from onecode.cli.build import build_gui, extract_gui
from onecode.cli.utils import ExtractionError


@working_directory(__file__)
def test_invalid_build(tmp_path):
    # an element that cannot be read fails the build instead of leaving the run form without it
    json_file = os.path.join(tmp_path, 'invalid_app_ui.json')

    with pytest.raises(ExtractionError) as excinfo:
        extract_gui(os.path.join('..', '..', 'data', 'invalid_app'), json_file, verbose=False)

    assert str(excinfo.value).splitlines()[1:] == [
        "  onecode.slider('slider', x, optional=True): NameError: name 'x' is not defined"
    ]
    assert not os.path.exists(json_file)


@working_directory(__file__)
def test_valid_build(capsys, tmp_path):
    json_file = os.path.join(tmp_path, 'valid_app_ui.json')
    extract_gui(os.path.join('..', '..', 'data', 'app'), json_file, verbose=False)

    assert capsys.readouterr().out == ""

    with open(os.path.join('..', '..', 'data', 'app', 'ground_truth_app_ui.json')) as f:
        gt = json.load(f)

    with open(json_file) as f:
        app_ui = json.load(f)

    # a flat object keyed by element key, in call order
    assert gt == app_ui
    assert list(gt) == list(app_ui)
    assert app_ui['my_l_slid_10']['dependencies'] == ['my_input', 'my_input_2']
    assert app_ui['my_input']['depends_on'] == ['my_l_slid_10']
    assert app_ui['csv']['metadata'] is True


def _write_app(path, body):
    with open(os.path.join(path, 'main.py'), 'w') as f:
        f.write(f"""import onecode


def run():
{body}


if __name__ == "__main__":
    onecode.main(run)
""")


def test_build_refuses_numeric_keys(tmp_path):
    _write_app(tmp_path, "    onecode.slider('1', 0.5)\n    onecode.slider('2', 0.5)")

    with pytest.raises(ValueError) as excinfo:
        build_gui(str(tmp_path))

    assert str(excinfo.value) == "Element keys cannot be made of digits only: 1, 2"


def test_build_unknown_dependency(tmp_path):
    _write_app(tmp_path, "    onecode.slider('x', 0.5, optional='$missing$ > 1')")

    app_ui = build_gui(str(tmp_path))

    assert app_ui['x']['depends_on'] == ['missing']
    assert app_ui['x']['dependencies'] == []
    assert list(app_ui) == ['x']


def test_build_v1_project():
    with pytest.raises(RuntimeError) as excinfo:
        build_gui(os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'v1_project'))

    assert str(excinfo.value).startswith("1.x project: pin onecode<2")
