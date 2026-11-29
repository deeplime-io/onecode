# CLI


## Create a new project
::: onecode.cli.create.main
!!! example
    ```bash
    onecode-create "Hello World"

    ⠋ Creating new OneCode project
    ✅ Created Hello World OneCode project in ./Hello_World

    ```


## Extract project parameters
::: onecode.cli.extract.main
!!! example
    ```bash
    # write the parameters and their default values, to edit and pass to `python main.py`
    onecode-extract params.json

    # write the parameters with all their attributes (kind, label, etc.)
    onecode-extract --all params_all.json

    ```


## Build the app UI description
::: onecode.cli.build.main
!!! example
    ```bash
    # write app_ui.json, the file OneCode Cloud builds the run form from
    onecode-build

    ```


## Get project requirements
::: onecode.cli.require.main
!!! example
    ```bash
    # guess the packages the app imports and write them to requirements.txt
    onecode-require

    # in a uv project (pyproject.toml with a [project] table), print the command instead
    onecode-require
    This app is a uv project: declare its packages with
      uv add matplotlib onecode pandas

    ```
