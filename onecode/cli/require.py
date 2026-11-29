# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import argparse
import os
import shlex
import tomllib
from typing import Optional

from ..utils.module import get_requirements, write_requirements


def _has_project_table(project_path: str) -> bool:
    """
    Tell whether the app declares its dependencies in a `pyproject.toml` `[project]` table, as
    `uv init` and `uv add` do.

    """
    pyproject = os.path.join(project_path, 'pyproject.toml')
    if not os.path.isfile(pyproject):
        return False

    try:
        with open(pyproject, 'rb') as f:
            return isinstance(tomllib.load(f).get('project'), dict)
    except (OSError, tomllib.TOMLDecodeError):
        return False


def require(
    project_path: str,
    output_file: str = 'requirements.txt',
    specify_version: bool = False
) -> Optional[str]:
    """
    Guess the packages an app needs from the modules its code imports (see
    [`get_requirements()`][onecode.utils.module.get_requirements]).

    When the app has a `pyproject.toml` with a `[project]` table (a uv project), nothing is
    written: the `uv add` command that declares the packages is returned instead. Otherwise the
    packages are written to `output_file`.

    Args:
        project_path: Path to the root of the OneCode project.
        output_file: Requirements file to write, relative to the working directory unless
            absolute.
        specify_version: Pin each package to the version found in the current Python environment.

    Returns:
        The `uv add` command for a uv project, otherwise None.

    """
    if _has_project_table(project_path):
        reqs = get_requirements(project_path, specify_version)
        return f"uv add {' '.join(shlex.quote(r) for r in reqs)}" if reqs else None

    write_requirements(output_file, project_path, specify_version)
    return None


def main() -> None:   # pragma: no cover
    """
    ```bash
    usage: onecode-require [-h] [--path PATH] [--specify-version] [output_file]

    Guess the packages the app imports: write them to a requirements file, or print the
    "uv add" command for a uv project (pyproject.toml with a [project] table)

    positional arguments:
      output_file        Path to the output requirements file (default: requirements.txt)

    options:
      -h, --help         show this help message and exit
      --path PATH        Path to the project root directory if not the current working directory
      --specify-version  Specify the version if package is present in the current Python environment
    ```

    """
    parser = argparse.ArgumentParser(
        description=(
            'Guess the packages the app imports: write them to a requirements file, or print'
            ' the "uv add" command for a uv project (pyproject.toml with a [project] table)'
        )
    )
    parser.add_argument(
        'output_file',
        nargs='?',
        default='requirements.txt',
        help='Path to the output requirements file (default: requirements.txt)'
    )
    parser.add_argument(
        '--path',
        required=False,
        help='Path to the project root directory if not the current working directory'
    )
    parser.add_argument(
        '--specify-version',
        help='Specify the version if package is present in the current Python environment',
        action='store_true'
    )
    args = parser.parse_args()

    project_path = args.path if args.path is not None else os.getcwd()
    command = require(project_path, args.output_file, args.specify_version)

    if command is not None:
        print("This app is a uv project: declare its packages with")
        print(f"  {command}")
    elif _has_project_table(project_path):
        print("No package to add")
    else:
        print(f"Packages written to {args.output_file}")
