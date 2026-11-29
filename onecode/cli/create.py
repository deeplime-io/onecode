# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

import argparse
import os
import shutil

from slugify import slugify
from yaspin import yaspin


def create(
    project_path: str,
    name: str,
    cli: bool = True
) -> str:
    """
    Create a new OneCode project in a new folder named after the project, e.g. `My_App` for
    `"My App"`.

    Args:
        project_path: Path to the folder where to put the new OneCode project.
        name: Name of the new OneCode project.
        cli: Set to False to raise errors instead of printing them.

    Raises:
        ValueError: if the name is empty.
        FileExistsError: if the project folder already exists.

    Returns:
        Path to the new project folder.

    """
    folder_name = slugify(name, lowercase=False, separator='_')
    project_path = os.path.join(project_path, folder_name)

    with yaspin(text="Creating new OneCode project") as spinner:
        try:
            if not folder_name:
                raise ValueError('Empty project name')

            if os.path.exists(project_path):
                raise FileExistsError(
                    f'A file or a directory with the path {project_path} already exists'
                )

            shutil.copytree(os.path.join(os.path.dirname(__file__), 'skeleton'), project_path)

            readme = os.path.join(project_path, 'README.md')
            with open(readme, 'r') as f:
                content = f.read()
            with open(readme, 'w') as f:
                f.write(f'# {name}\n\n{content}')

            spinner.text = f"Created {name} OneCode project in {project_path}"
            spinner.ok("✅")

        except Exception as e:
            spinner.text = f"{e}"
            spinner.fail("💥 [Failed] -")

            if not cli:
                raise e

            raise SystemExit(1)

    return project_path


def main() -> None:    # pragma: no cover
    """
    ```bash
    usage: onecode-create [-h] [--path PATH] name

    Create a new OneCode project

    positional arguments:
      name         Name of the new OneCode project, e.g. "My App" (folder My_App)

    options:
      -h, --help   show this help message and exit
      --path PATH  Folder in which to create the project, the current working directory by default
    ```

    """
    parser = argparse.ArgumentParser(description='Create a new OneCode project')
    parser.add_argument(
        'name',
        help='Name of the new OneCode project, e.g. "My App" (folder My_App)'
    )
    parser.add_argument(
        '--path',
        default=os.getcwd(),
        help='Folder in which to create the project, the current working directory by default'
    )
    args = parser.parse_args()

    create(args.path, args.name)
