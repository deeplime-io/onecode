## Getting started

Your app is `main.py`: write your code in its `run()` function and keep the
`if __name__ == "__main__":` block at the end, which runs it.

* Put the app's inputs and outputs in `run()`, e.g. `onecode.text_input(...)` or
  `onecode.file_output(...)`. Each input key must be unique.
* Split bigger apps into modules or packages next to `main.py` and import them as usual
  (`from helpers import clean`). OneCode follows these imports to find the inputs.
* List the packages your code needs in `requirements.txt`. `onecode-require` can guess them
  from your imports.

## Running your app

Set up the environment once, with [uv](https://docs.astral.sh/uv/):

```bash
uv venv
uv pip install -r requirements.txt
```

Run with the default values written in the code:

```bash
uv run python main.py
```

Run with other values: extract the parameters to a file, edit it, then pass it to the app:

```bash
uv run onecode-extract params.json
uv run python main.py params.json
```

Input files are read from `data/` and outputs are written to `data/outputs/`, with
their list in `data/outputs/MANIFEST.txt`.
