# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import ast
import importlib
import os
from typing import Any, Dict, List, Optional, Set, Tuple

import pydash

import onecode
from onecode.pycg.pycg import CallGraphGenerator as _CallGraphGenerator
from onecode.pycg.utils.constants import CALL_GRAPH_OP as _CALL_GRAPH_OP

from ..base import enums
from ..base.project import Project
from ..elements.input_element import InputElement
from ..utils.module import get_call_graph_entry_files

ENTRY_POINT = "main.run"
"""Call-graph name of the app's entry function: `run()` in `main.py`."""


class ExtractionError(RuntimeError):
    """
    Raised by [`process()`][onecode.cli.utils.process] when input elements cannot be read,
    after every call is evaluated.

    Attributes:
        failures: `(code, error)` for each element call that could not be evaluated.

    """
    def __init__(self, failures: List[Tuple[str, Exception]]):
        self.failures = failures
        count = len(failures)
        lines = [
            f"{count} input element{'s' if count > 1 else ''} could not be read. "
            "Element arguments are evaluated without running the app: they can use values "
            "written in the call, `onecode`, its enums such as `FileFilter.CSV`, and `os`, "
            "but not the app's own variables."
        ]
        lines += [f"  {code}: {type(e).__name__}: {e}" for code, e in failures]
        super().__init__("\n".join(lines))


def _eval_namespace() -> Dict[str, Any]:
    """
    The names an element call is evaluated with: `onecode`, its enums (`FileFilter`, `Mode`, etc.)
    as `from onecode import FileFilter` gives them, and `os`, as in 1.x.

    """
    namespace = {name: value for name, value in vars(enums).items() if not name.startswith('_')}
    namespace.update(onecode=onecode, os=os)
    return namespace


def _graph_key(name: str) -> str:
    """
    Normalize a call-graph name across platforms: module names are dotted (`lib.stats.mean`),
    and a path separator left in one (`lib\\stats.mean` on Windows) becomes a dot too.

    """
    return name.replace('\\', '.')


def extract_calls(
    entry_point: str,
    graph: Dict,
    calls: List[Dict[str, str]],
    verbose: bool = False,
    _visited: Optional[Set[str]] = None
) -> None:
    """
    Given a code Call Graph, extract only the code calls related to OneCode elements, walking
    the graph from the given entry point.

    Args:
        entry_point: Call Graph function name from which to start the extraction from, e.g.
            `main.run`.
        graph: Enriched call graph produced by the vendored generator in `onecode.pycg`
            (Apache-2.0, derived from PyCG).
        calls: List of calls as `{"func": <function_name>, "loc": <code_to_eval>}` where results
            are aggregated. These `calls` are typically piped to
            [`process()`][onecode.cli.utils.process] for JSON extraction.
        verbose: If True, print out debug information such as elements being processed.

    """
    # Elements are registered using class name, e.g.: onecode.TextInput
    # However here we are dealing with their snake case counterpart, e.g.: onecode.text_input
    registered_elements = {
        f"{ent.split('.')[0]}.{pydash.snake_case(ent.split('.')[1])}"
        for ent in Project().registered_elements
    }

    if _visited is None:
        _visited = set()
        graph = {_graph_key(k): v for k, v in graph.items()}

    entry_point = _graph_key(entry_point)
    if entry_point in _visited or entry_point not in graph:
        return
    _visited.add(entry_point)

    for fn in graph[entry_point]:
        normed = _graph_key(fn['normed'])

        if normed in registered_elements:
            if verbose:
                print(f" >> ({entry_point}) function {normed} ✅")

            # replace original function name with normed name
            code = ast.parse(fn['code'])
            code.body[0].value.func = ast.parse(normed)
            calls.append({
                "func": normed,
                "loc": ast.unparse(code).strip()
            })
        else:
            if verbose:
                print(f" >> ({entry_point}) function {normed} ⏩")

            extract_calls(normed, graph, calls, verbose, _visited)


def process_call_graph(
    project_path: Optional[str] = None,
    verbose: bool = False
) -> List[Dict[str, str]]:
    """
    Process a OneCode project to extract the code calls related to OneCode elements, in call
    order, starting from the `run()` function of its `main.py`. Code that `main.py` imports
    (modules or packages next to it) is followed.

    Args:
        project_path: Path to the root of the OneCode project. Defaults to the working directory.
        verbose: If True, print out debug information such as elements being processed.

    Raises:
        RuntimeError: if the folder is a OneCode 1.x project (it holds a `.onecode.json`).
        FileNotFoundError: if `main.py` is missing.

    Returns:
        The list of OneCode elements code statements ready to be evaluated, as
        `{"func": <function_name>, "loc": <code_to_eval>}`.

    """
    project_path = os.path.abspath(project_path if project_path is not None else os.getcwd())
    entry_files = get_call_graph_entry_files(project_path)

    cg = _CallGraphGenerator(
        entry_files,
        project_path,
        -1,
        _CALL_GRAPH_OP
    )
    cg.analyze()

    calls = []
    extract_calls(ENTRY_POINT, cg.output_enriched(), calls, verbose)

    return calls


def _element_class(func: str) -> type:
    """
    Get the element class behind an element function name, e.g. `onecode.TextInput` for
    `onecode.text_input`.

    """
    module, name = func.rsplit('.', 1)
    return getattr(importlib.import_module(module), pydash.pascal_case(name))


def process(calls: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Evaluate the given calls such as:
    - only input elements are considered, output elements are skipped.
    - result of evaluation is interpreted as (key, value) and aggregated in the final
        dictionnary returned by this function, in call order.

    Ensure the proper `Project().mode` is set before calling this function (as it will control
    the evaluation of the code call). This function is typically used for `InputElement` JSON
    extraction. Although `onecode-extract` and `onecode-build` directly pipe the calls from the
    code call graph (through [`process_call_graph()`][onecode.cli.utils.process_call_graph]), you
    may input your own code calls (see example below).

    Args:
        calls: List of `{"func": <function_name>, "loc": <code_to_eval>}` where `func` is the name
            of the function corresponding to the `InputElement` (i-e its snake case form), and
            `loc` is the "line of code" to evaluate through the Python interpreter.

    Element arguments are evaluated without running the app: they can use values written in the
    call, `onecode`, its enums under their own names (`FileFilter.CSV` as well as
    `onecode.FileFilter.CSV`), and `os`.

    Raises:
        ExtractionError: if any input element call cannot be evaluated, e.g. an argument names a
            variable of the app. Every call is evaluated first, and the error lists each failure.

    Returns:
        A dictionnary containing the results of the code evaluation associated to their key id.

    !!! example
        ```py
        from onecode import Mode, Project
        from onecode.cli.utils import process, process_call_graph

        Project().mode = Mode.EXTRACT_ALL

        # processing a single call of Slider element
        process([{"func": "onecode.slider", "loc": "onecode.slider('my_slider', 0.4)"}])
        # => returns the JSON for this parameter, i-e:
        # { "my_slider": { "kind": "Slider", "value": 0.4, "label": "my_slider", ... } }

        # piping the entire call graph of a OneCode Project
        params = process(process_call_graph(project_path))
        ```

    """
    params = {}
    failures = []
    namespace = _eval_namespace()

    for code in calls:
        try:
            if issubclass(_element_class(code['func']), InputElement):
                k, v = eval(code['loc'], dict(namespace))
                params[k] = v

        except Exception as e:
            failures.append((code['loc'], e))

    if failures:
        raise ExtractionError(failures)

    return params
