# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import argparse
import json
import os
from typing import Optional

from yaspin import yaspin

from ..base.enums import Mode
from ..base.project import Project
from .utils import process, process_call_graph


def extract_json(
    project_path: str,
    to_file: str,
    all: Optional[bool] = False,
    verbose: bool = False
) -> None:
    """
    Extract the input parameters of the given OneCode project and dump them to the specified file.

    Args:
        project_path: Path to the root of the OneCode project.
        to_file: Path of the output file to dump the JSON to.
        all: If False, extract only the values of the parameters (a parameters file to edit and
            pass to `python main.py`), otherwise extract values and associated data such as
            `label`, `kind`, etc.
        verbose: If True, print out debug information.

    """
    Project().mode = Mode.EXTRACT_ALL if all else Mode.EXTRACT
    parameters = process(process_call_graph(project_path, verbose))

    with open(to_file, 'w') as out:
        json.dump(parameters, out, indent=4)


def main(cli: bool = True) -> None:    # pragma: no cover
    """
    ```bash
    usage: onecode-extract [-h] [--all] [--path PATH] [--verbose] output_file

    Extract OneCode project parameters to JSON file

    positional arguments:
      output_file  Path to the output JSON file

    options:
      -h, --help   show this help message and exit
      --all        Extract parameters with their full info set
      --path PATH  Path to the project root directory if not the current working directory
      --verbose    Print verbose information when processing files
    ```

    """
    parser = argparse.ArgumentParser(
        description='Extract OneCode project parameters to JSON file'
    )
    parser.add_argument(
        'output_file',
        help='Path to the output JSON file'
    )
    parser.add_argument(
        '--all',
        help='Extract parameters with their full info set',
        action='store_true'
    )
    parser.add_argument(
        '--path',
        required=False,
        help='Path to the project root directory if not the current working directory'
    )
    parser.add_argument(
        '--verbose',
        help='Print verbose information when processing files',
        action='store_true'
    )
    args = parser.parse_args()

    with yaspin(text="Extracting parameters") as spinner:
        try:
            project_path = args.path if args.path is not None else os.getcwd()

            out_filename = args.output_file if args.output_file.endswith('.json') \
                else f'{args.output_file}.json'

            extract_json(project_path, out_filename, args.all, args.verbose)

            spinner.text = f"Parameters extracted to {out_filename}"
            spinner.ok("✅")

        except Exception as e:
            spinner.text = f"{e}"
            spinner.fail("💥 [Failed] -")

            if not cli:
                raise e

            raise SystemExit(1)
