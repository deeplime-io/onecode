# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import importlib.metadata
import importlib.util
import os
from collections import OrderedDict
from typing import Dict, List, Optional, Union

from onecode.pycg.pycg import CallGraphGenerator as _CallGraphGenerator
from onecode.pycg.utils.constants import CALL_GRAPH_OP as _CALL_GRAPH_OP

_V1_CONFIG_FILE = ".onecode.json"


def check_project(project_path: str) -> str:
    """
    Check that the given folder is the root of a OneCode 2.x app, i-e it holds a `main.py`.

    Args:
        project_path: Path to the root of the OneCode project.

    Returns:
        Absolute path to the app's `main.py`.

    Raises:
        RuntimeError: if the folder is a OneCode 1.x project (it holds a `.onecode.json`).
        FileNotFoundError: if `main.py` is missing.

    """
    project_path = os.path.abspath(project_path)
    if os.path.isfile(os.path.join(project_path, _V1_CONFIG_FILE)):
        raise RuntimeError(
            f"1.x project: pin onecode<2 ({_V1_CONFIG_FILE} found in {project_path})"
        )

    main_py = os.path.join(project_path, 'main.py')
    if not os.path.isfile(main_py):
        raise FileNotFoundError(f'main.py not found in {project_path}')

    return main_py


def get_call_graph_entry_files(project_path: str) -> List[str]:
    """
    Return the Python entry files used for static call-graph analysis: the app's `main.py`.
    The analysis follows its imports from there, so modules and packages next to `main.py` are
    analyzed when `main.py` imports them, and unrelated files (e.g. `.venv`, unused scripts) are
    not.

    Args:
        project_path: Path to the root of the OneCode project.

    Returns:
        Absolute paths to the entry Python files.

    Raises:
        RuntimeError: if the folder is a OneCode 1.x project.
        FileNotFoundError: if `main.py` is missing.

    """
    return [check_project(project_path)]


def get_imported_modules(scripts_folder: str) -> List[str]:
    """
    Get the names of the external modules imported by an app's code, following the imports
    from its `main.py`.

    Args:
        scripts_folder: root folder of the app, holding `main.py`.

    Returns:
        List of modules names imported by the app's code.

    """
    scripts_folder = os.path.abspath(scripts_folder)
    entry_files = get_call_graph_entry_files(scripts_folder)
    cg = _CallGraphGenerator(
        entry_files,
        scripts_folder,
        0,
        _CALL_GRAPH_OP
    )
    cg.analyze()

    return list(cg.output_external_mods().keys() - {'<builtin>'})


def _find_version(dist_name: str) -> Optional[str]:
    """
    Find the version of the distribution package if found.

    Args:
        dist_name: package distribution name (may be different from import name).

    Return:
        The version of the package or None if not found.

    """
    ctx = importlib.metadata.DistributionFinder.Context(name=dist_name)
    candidates = importlib.metadata.Distribution.discover(context=ctx)
    dist = next(iter(candidates), None)

    return dist.version if dist is not None else None


def _module_info(modules: List[str]) -> Dict[str, Dict[str, Union[bool, None, str]]]:
    """
    Describe each imported module: whether it is present in the current Python environment,
    whether it is part of the standard library, its distribution name and its version.

    Args:
        modules: list of import names.

    Returns:
        Modules metadata organized by module names.

    """
    # map import names into distributions names
    # - find_spec() work on import name (will return if module is present, builtin or not)
    # - packages_distributions() is a dictionnary mapping from import name into distribution name
    # => builtins packages are the ones present in the env but not found in the distributions.
    distributions = importlib.metadata.packages_distributions()

    mods = OrderedDict()
    for m in sorted(modules):
        in_env = importlib.util.find_spec(m) is not None
        dist_name = distributions.get(m, [m])[0]
        version = _find_version(dist_name)

        mods[m] = {
            "in_env": in_env,
            "builtin": in_env and version is None,
            "version": version,
            "dist_name": dist_name,
        }

    return mods


def get_requirements(
    scripts_folder: str,
    specify_version: bool = False
) -> List[str]:
    """
    Guess the packages required by an app from the modules its code imports.

    !!! note
        The list of modules may not be 100% accurate as it uses heuristics to do so.

    Args:
        scripts_folder: root folder of the app, holding `main.py`.
        specify_version: pin each package to the version found in the current Python
            environment, when found.

    Returns:
        Requirement strings, e.g. `["numpy", "pandas"]` or `["numpy==2.3.0", "pandas==2.3.3"]`.

    """
    reqs = []
    for m in _module_info(get_imported_modules(scripts_folder)).values():
        if m["builtin"]:
            continue

        req = m["dist_name"]
        if specify_version and m["version"] is not None:     # pragma: no cover
            req = f"{req}=={m['version']}"

        if req not in reqs:
            reqs.append(req)

    return reqs


def write_requirements(
    to_file: str,
    scripts_folder: str = os.getcwd(),
    specify_version: bool = False
) -> None:
    """
    Write the guessed required packages as a file (see
    [`get_requirements()`][onecode.utils.module.get_requirements]).

    Args:
        to_file: file in which required modules will be output.
        scripts_folder: root folder of the app, holding `main.py`. Defaults to the working
            directory.
        specify_version: lock to a specific version when found in current Python environment.

    """
    reqs = get_requirements(scripts_folder, specify_version)
    with open(to_file, 'w') as f:
        for req in reqs:
            f.write(f"{req}\n")
