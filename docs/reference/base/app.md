# Running an app

An app is a `main.py` holding a `run()` function and ending with:

```python
if __name__ == "__main__":
    onecode.main(run)
```

`python main.py` runs it with the default values written in the code, and
`python main.py params.json` with the values of a parameters file, as written by
`onecode-extract` or sent by OneCode Cloud.

::: onecode.base.app.main
