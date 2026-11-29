import time

import matplotlib.pyplot as plt
import pandas as pd
import sklearn  # noqa: F401

import onecode


def run_tools():
    onecode.Logger.info(f"Current time: {time.time()}")
    pd.read_csv("blabla.csv")
    plt.show()
