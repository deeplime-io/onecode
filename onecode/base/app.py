# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import argparse
import json
import logging
import os
from typing import Any, Callable, List, Optional

from .enums import Mode
from .logger import Logger
from .project import Project


def main(
    run: Callable[[], Any],
    argv: Optional[List[str]] = None,
    handler: Optional[logging.Handler] = None
) -> str:
    """
    Run a OneCode app: this is what `python main.py [params.json]` calls.

    Without a parameters file, every element takes the default value written in the code
    (`Mode.EXECUTE`). With one, the values come from the file (`Mode.LOAD_THEN_EXECUTE`), as
    written by `onecode-extract` or sent by OneCode Cloud. The output manifest left by a previous
    run is removed before `run()` starts.

    Args:
        run: The app's entry function, called with no arguments.
        argv: Command line arguments, `sys.argv[1:]` when None.
        handler: Optional logging handler added to the OneCode Logger, in addition to the console.

    Returns:
        Path to the run's output manifest (`<data>/outputs/MANIFEST.txt`).

    Raises:
        FileNotFoundError: if the parameters file does not exist.

    !!! example
        ```py title="main.py"
        import onecode


        def run():
            name = onecode.text_input("name", "World", label="Your name")
            onecode.Logger.info(f"Hello {name}!")


        if __name__ == "__main__":
            onecode.main(run)
        ```

        ```bash
        python main.py                  # default values
        onecode-extract params.json     # write the parameters to a file and edit it
        python main.py params.json      # values from the file
        ```

    """
    parser = argparse.ArgumentParser(description="Run this OneCode app")
    parser.add_argument("file", nargs="?", help="Path to a JSON parameters file")
    args = parser.parse_args(argv)

    project = Project()
    Logger().reset()
    Logger().add_handler(handler)

    if args.file is None:
        project.mode = Mode.EXECUTE
        project.data = None
    else:
        if not os.path.isfile(args.file):
            raise FileNotFoundError(f"Input parameters file {args.file} does not exist")

        with open(args.file, "r") as f:
            project.data = json.load(f)

        project.mode = Mode.LOAD_THEN_EXECUTE
        Logger.info(f"Using parameters from {args.file}")

    manifest = project.get_output_manifest()
    if os.path.exists(manifest):
        os.remove(manifest)

    run()

    return manifest
