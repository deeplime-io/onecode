import json
import os

import pytest
from datatest import working_directory

from onecode.cli.extract import extract_json
from onecode.cli.utils import ExtractionError


@working_directory(__file__)
def test_invalid_extract(tmp_path):
    json_file = os.path.join(tmp_path, 'invalid_extraction.json')

    with pytest.raises(ExtractionError) as excinfo:
        extract_json(os.path.join('..', '..', 'data', 'invalid_app'), json_file)

    assert str(excinfo.value).splitlines()[1:] == [
        "  onecode.slider('slider', x, optional=True): NameError: name 'x' is not defined"
    ]
    assert not os.path.exists(json_file)


@working_directory(__file__)
def test_valid_extract_all(tmp_path):
    json_file = os.path.join(tmp_path, 'valid_extraction.json')
    extract_json(os.path.join('..', '..', 'data', 'app'), json_file, all=True, verbose=False)

    with open(os.path.join('..', '..', 'data', 'app', 'ground_truth_all.json')) as f:
        gt = json.load(f)

    with open(json_file) as f:
        params = json.load(f)

    assert gt == params
    assert list(gt) == list(params)


@working_directory(__file__)
def test_valid_extract_verbose(capsys, tmp_path):
    json_file = os.path.join(tmp_path, 'valid_extraction.json')
    extract_json(os.path.join('..', '..', 'data', 'app'), json_file, verbose=True)

    captured = capsys.readouterr()

    with open(os.path.join('..', '..', 'data', 'app', 'ground_truth.json')) as f:
        gt = json.load(f)

    with open(json_file) as f:
        params = json.load(f)

    assert gt == params
    assert list(gt) == list(params)

    # the walk starts at main.run and follows a module next to main.py (preprocess),
    # a package module (steps.analysis), a relative import inside the package (steps.sliders)
    # and an aliased import (steps.files); unused.py is never reached
    assert """ >> (main.run) function preprocess.preprocess ⏩
 >> (preprocess.preprocess) function onecode.csv_reader ✅
 >> (preprocess.preprocess) function onecode.dropdown ✅
 >> (preprocess.preprocess) function onecode.Logger.info ⏩
 >> (preprocess.preprocess) function onecode.Logger.info ⏩
 >> (preprocess.preprocess) function onecode.file_output ✅
 >> (preprocess.preprocess) function onecode.Logger.info ⏩
 >> (main.run) function steps.analysis.estimate ⏩
 >> (steps.analysis.estimate) function onecode.Project ⏩
 >> (steps.analysis.estimate) function onecode.Logger.info ⏩
 >> (steps.analysis.estimate) function onecode.Logger.info ⏩
 >> (steps.analysis.estimate) function onecode.Logger.info ⏩
 >> (steps.analysis.estimate) function onecode.Logger.warning ⏩
 >> (steps.analysis.estimate) function onecode.Logger.error ⏩
 >> (steps.analysis.estimate) function onecode.Logger.critical ⏩
 >> (steps.analysis.estimate) function steps.sliders.xx ⏩
 >> (steps.sliders.xx) function onecode.slider ✅
 >> (steps.sliders.xx) function <builtin>.type ⏩
 >> (steps.sliders.xx) function onecode.Logger.info ⏩
 >> (steps.sliders.xx) function onecode.Logger.info ⏩
 >> (steps.sliders.xx) function steps.sliders.yy ⏩
 >> (steps.sliders.yy) function onecode.slider ✅
 >> (steps.sliders.yy) function onecode.Logger.info ⏩
 >> (main.run) function steps.files.pick_files ⏩
 >> (steps.files.pick_files) function onecode.slider ✅
 >> (steps.files.pick_files) function onecode.Logger.info ⏩
 >> (steps.files.pick_files) function onecode.file_input ✅
 >> (steps.files.pick_files) function onecode.Logger.info ⏩
 >> (steps.files.pick_files) function onecode.file_input ✅
 >> (steps.files.pick_files) function onecode.Logger.info ⏩
""" == captured.out
