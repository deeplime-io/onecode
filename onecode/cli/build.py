# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import argparse
import json
import os
import sys
from typing import Any, Dict, Optional

from ..base.enums import Mode
from ..base.project import Project
from .utils import process, process_call_graph


def build_gui(
    project_path: Optional[str] = None,
    verbose: bool = False
) -> Dict[str, Any]:
    """
    Build the UI description of a OneCode app for OneCode Cloud: a flat object keyed by element
    key, in call order. Each entry holds the element's attributes (as written by
    `onecode-extract --all`) plus:

    - `metadata`: whether the element provides metadata to the UI.
    - `depends_on`: keys of the elements this element's attributes depend on.
    - `dependencies`: keys of the elements whose attributes depend on this element.

    Args:
        project_path: Path to the root of the OneCode project. Defaults to the working directory.
        verbose: If True, print out debug information.

    Raises:
        ExtractionError: if an input element cannot be read (see
            [`process()`][onecode.cli.utils.process]).
        ValueError: if an element key is made of digits only: JavaScript orders such keys first,
            so the UI would lose the call order.

    Returns:
        The UI description.

    """
    Project().mode = Mode.BUILD_GUI
    items = process(process_call_graph(project_path, verbose))

    numeric_keys = [key for key in items if key.isdigit()]
    if numeric_keys:
        raise ValueError(
            f"Element keys cannot be made of digits only: {', '.join(numeric_keys)}"
        )

    # refactor dependencies for easier triggering from the UI
    deps = {}
    for key, props in items.items():
        props["dependencies"] = []

        for elt in props["depends_on"]:
            deps.setdefault(elt, [])
            if key not in deps[elt]:
                deps[elt].append(key)

    for elt_from, elt_to in deps.items():
        if elt_from in items:
            items[elt_from]["dependencies"] = elt_to

    return items


def extract_gui(
    project_path: str,
    to_file: str,
    verbose: bool = False
) -> None:
    """
    Write the UI description of a OneCode app (see
    [`build_gui()`][onecode.cli.build.build_gui]) to a JSON file, typically `app_ui.json`.

    Args:
        project_path: Path to the root of the OneCode project.
        to_file: Path of the output file to dump the JSON to.
        verbose: If True, print out debug information.

    Raises:
        ExtractionError: if an input element cannot be read. The file is not written.

    """
    items = build_gui(project_path, verbose)

    with open(to_file, 'w') as out:
        json.dump(items, out, indent=4)


def main() -> None:   # pragma: no cover
    """
    ```bash
    usage: onecode-build [-h] [--output_file OUTPUT_FILE] [--path PATH] [--verbose]

    Write the OneCode app UI description (app_ui.json) for OneCode Cloud.

    options:
      -h, --help            show this help message and exit
      --output_file OUTPUT_FILE
                            Path to the output JSON file
      --path PATH           Path to the project root directory if not the current working directory
      --verbose             Print verbose information when processing files
    ```

    """
    parser = argparse.ArgumentParser(
        description='Write the OneCode app UI description (app_ui.json) for OneCode Cloud.'
    )
    parser.add_argument(
        '--output_file',
        default='app_ui.json',
        help='Path to the output JSON file'
    )
    parser.add_argument(
        '--path',
        required=False,
        help='Path to the project root directory if not the current working directory'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Print verbose information when processing files'
    )
    args = parser.parse_args()

    project_path = args.path if args.path is not None else os.getcwd()

    out_filename = args.output_file if args.output_file.endswith('.json') \
        else f'{args.output_file}.json'

    try:
        extract_gui(project_path, out_filename, args.verbose)
    except (FileNotFoundError, RuntimeError, ValueError) as e:
        print(f"💥 [Failed] - {e}", file=sys.stderr)
        raise SystemExit(1)
