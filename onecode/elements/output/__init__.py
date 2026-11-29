# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

"""
Built-in output elements. Each element is a class (e.g. `FileOutput`) and a function of the
same name in snake case (e.g. `file_output`) that creates the element and calls it, so that app
code reads `x = onecode.file_output(...)`.

"""

from typing import Any, List, Optional

from ...base.project import Project
from .file_output import FileOutput

for _cls in (FileOutput,):
    Project().register_element(f"onecode.{_cls.__name__}")


def file_output(
    key: str,
    value: str,
    label: Optional[str] = None,
    tags: Optional[List[str]] = None,
    make_path: bool = False,
    **kwargs: Any
):
    """
    Basic information about the file, such as size and file path.

    Args:
        key: ID of the element. It must be unique as it is the key used to story data in
            Project(), otherwise it will lead to conflicts at runtime in execution mode.
            The key will be transformed into snake case and slugified to avoid
            any special character or whitespace. Note that an ID cannot start with `_`. Try to
            choose a key that is meaningful for your context (see
            [examples projects](https://github.com/deeplime-io/onecode/tree/1.x/examples)).
        value: Path to the output file. Unless absolute, a path is relative to the `outputs`
            folder inside the data folder (`data/outputs/`).
        label: Typically to be used for display purpose only. If not defined, it
            will default to the `key`.
        tags: Optional meta-data information about the expected file. This information is only
            used when the JSON output attributes are written to the output manifest.
        make_path: True to create the directory structure of the given file path.
        **kwargs: Extra user meta-data to attach to the element. Argument names cannot overwrite
            existing attributes or methods name such as `_validate`, `_value`, etc.

    Raises:
        ValueError: if the `key` is empty or starts with `_`.
        AttributeError: if one the `kwargs` conflicts with an existing attribute or method.

    !!! example
        ```py
        from onecode import file_output, Mode, Project

        Project().mode = Mode.EXECUTE

        file = file_output(
            key="FileOutput",
            value="/path/to/file.txt",
            label="My FileOutput",
            tags=['TXT'],
            make_path=True
        )

        with open(file, 'w') as f:
            f.write('Hello OneCode!')

        print(file)
        ```

        ```py title="Output"
        # create /path/to folders
        "/path/to/file.txt"
        ```

    """
    return FileOutput(key, value=value, label=label, tags=tags, make_path=make_path, **kwargs)()
