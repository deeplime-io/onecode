# SPDX-FileCopyrightText: 2023-2024 DeepLime <contact@deeplime.io>
# SPDX-License-Identifier: MIT

from enum import StrEnum


class Env(StrEnum):
    """
    Available environment variables for OneCode projects:

    - `ONECODE_PROJECT_DATA`: use this variable to overwrite default data location
    :octicons-arrow-both-24: `"ONECODE_PROJECT_DATA"`

    Configuration options can also be set from the environment: `ONECODE_CONFIG_<OPTION>` sets
    a string option and `ONECODE_FLAG_<OPTION>` a boolean one
    (e.g. `ONECODE_FLAG_LOGGER_TIMESTAMP=0`).
    See [ConfigOption][onecode.ConfigOption].

    """
    ONECODE_PROJECT_DATA    = "ONECODE_PROJECT_DATA"    # noqa: E221


class ConfigOption(StrEnum):
    """
    Available options to control the configuration of the project.

    - `LOGGER_TIMESTAMP`: to timestamp the logs :octicons-arrow-both-24: `"LOGGER_TIMESTAMP": True`
    - `CLOUD_ENV`: set to True by OneCode Cloud when it runs the app, so that app code can tell it
        runs on the Cloud (e.g. to skip opening a display) :octicons-arrow-both-24:
        `"CLOUD_ENV": False`

    !!! example
        ```py
        from onecode import ConfigOption, Project

        if Project().get_config(ConfigOption.CLOUD_ENV):
            ...  # running on OneCode Cloud
        ```

    """
    LOGGER_TIMESTAMP    = "LOGGER_TIMESTAMP"        # noqa: E221
    CLOUD_ENV           = "CLOUD_ENV"               # noqa: E221


class Mode(StrEnum):
    """
    Available modes to run OneCode projects:

    - `CONSOLE`: return the initial element class. Typically used in the interactive Python console.
        It is the default `Project()` mode. :octicons-arrow-both-24: `"_console"`
    - `EXECUTE`: run the project with the default provided values. Typically used for running the
        Python scripts from the command line: `python main.py` :octicons-arrow-both-24: `"_execute"`
    - `LOAD_THEN_EXECUTE`: read parameters previously loaded in `Project().data`. Typically used for
        running the Python scripts from the command line: `python main.py params.json`
        :octicons-arrow-both-24: `"_load_then_execute"`
    - `EXTRACT`: extract parameters and their default value to JSON. It may be used either through
        regular Python scripts or the CLI. :octicons-arrow-both-24: `"_extract"`
    - `EXTRACT_ALL`: extract parameters, their default value and all their attributes
        (kind, name, etc.) to JSON. It may be used either through regular Python scripts or the CLI.
        :octicons-arrow-both-24: `"_extract_all"`
    - `BUILD_GUI`: write the UI file (JSON format) readable by OneCode Cloud to build the
        graphical user interface :octicons-arrow-both-24: `"_build_gui"`

    These modes correspond to the function names of the Input/Output Element objects (e.g.
    `InputElement._execute()`). Therefore you can extend an element with a new mode by
    implementing a new method in a derived class and setting the mode to its name.

    !!! example
        ```py
        from onecode import Project, TextInput


        class MyTextInput(TextInput):
            def _my_new_mode(self):
                return self.key, len(self.value)


        Project().mode = '_my_new_mode'
        print(MyTextInput('name', 'World')())
        ```

        ```py title="Output"
        ('name', 5)
        ```

    """
    CONSOLE             = "_console"                 # noqa: E221
    EXECUTE             = "_execute"                 # noqa: E221
    LOAD_THEN_EXECUTE   = "_load_then_execute"       # noqa: E221
    EXTRACT             = "_extract"                 # noqa: E221
    EXTRACT_ALL         = "_extract_all"             # noqa: E221
    BUILD_GUI           = "_build_gui"               # noqa: E221


class ElementType(StrEnum):
    """
    Available element type variables. These element types are typically used by specific modes
    (e.g. `EXTRACT` and `EXTRACT_ALL` modes).

    - `INPUT`: `InputElement` type :octicons-arrow-both-24: `"INPUT"`
    - `OUTPUT`: `OutputElement` Type :octicons-arrow-both-24: `"OUTPUT"`

    """
    INPUT       = "INPUT"          # noqa: E221
    OUTPUT      = "OUTPUT"         # noqa: E221


class FileFilter(tuple):
    """
    Available file filters, typically used by FileInput Element. It allows to
    filter file selection within the Open File Dialog. File filters are a Tuple made of 2 parts:
    `(name of the filter, file extensions separated by whitespaces)`.

    * `CSV` :octicons-arrow-both-24: `("CSV", ".csv")`
    * `PYTHON`:octicons-arrow-both-24: `("Python", ".py")`
    * `IMAGE` :octicons-arrow-both-24: `("Image", ".jpg .png .jpeg")`
    * `ZIP` :octicons-arrow-both-24: `("ZIP", ".zip .gz .tar.gz .7z")`

    """
    CSV       = ("CSV", ".csv")                        # noqa: E221
    PYTHON    = ("Python", ".py")                      # noqa: E221
    IMAGE     = ("Image", ".jpg .png .jpeg")           # noqa: E221
    ZIP       = ("ZIP", ".zip .gz .tar.gz .7z")        # noqa: E221
