import onecode

import steps.files as files
from steps import analysis
from preprocess import preprocess


def run():
    preprocess()
    analysis.estimate()
    files.pick_files()


if __name__ == "__main__":
    onecode.main(run)
