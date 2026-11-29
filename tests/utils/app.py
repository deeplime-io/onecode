import importlib.util
import os
import shutil
import sys
import tempfile
import uuid

from slugify import slugify

import onecode


def _clean_folder(folder: str):
    tmp = tempfile.gettempdir()
    path = os.path.join(tmp, folder)

    if os.path.exists(path):
        shutil.rmtree(path)

    return tmp


def _generate_app_name():
    name = f"My App Id_{uuid.uuid4().hex[:6]}"
    app_name = slugify(name, lowercase=False, separator=' ')
    app_folder = slugify(name, lowercase=False, separator='_')

    return app_name, app_folder


def _generate_csv_file(
    folder: str,
    to_file: str,
    empty: bool = False
) -> str:
    out_file = os.path.join(folder, 'data', to_file)
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    with open(out_file, 'w') as f:
        f.write("A,B,C\n")

        if not empty:
            f.write("0,1,2\n")
            f.write("3,4,5\n")

    return out_file


def _drop_loaded_modules(app_dir: str, main_module_name: str) -> None:
    for name, module in list(sys.modules.items()):
        path = getattr(module, '__file__', None) or ''
        if name == main_module_name or os.path.abspath(path).startswith(app_dir + os.sep):
            del sys.modules[name]


def run_project(app_dir: str, raw_args=None):
    """
    Run a generated OneCode app's ``main.py`` in this process, as ``python main.py`` would:
    ``sys.argv[0]``, ``sys.path`` and the working directory match such a launch so that
    ``Project`` resolves the data folder the same way and local imports resolve.
    """
    app_dir = os.path.abspath(app_dir)
    main_path = os.path.join(app_dir, "main.py")
    main_module_name = "_onecode_app_under_test"

    old_cwd = os.getcwd()
    old_argv0 = sys.argv[0]
    path_inserted = app_dir not in sys.path

    os.chdir(app_dir)
    sys.argv[0] = main_path
    if path_inserted:
        sys.path.insert(0, app_dir)

    _drop_loaded_modules(app_dir, main_module_name)
    onecode.Project().reset()

    try:
        spec = importlib.util.spec_from_file_location(main_module_name, main_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[main_module_name] = module
        spec.loader.exec_module(module)
        return onecode.main(module.run, [] if raw_args is None else raw_args)
    finally:
        _drop_loaded_modules(app_dir, main_module_name)
        if path_inserted and app_dir in sys.path:
            sys.path.remove(app_dir)
        sys.argv[0] = old_argv0
        os.chdir(old_cwd)
