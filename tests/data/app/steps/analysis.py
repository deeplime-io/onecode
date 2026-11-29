from onecode import Logger, Project

from .sliders import xx


def estimate():
    Logger.info(Project().data_root)
    Logger.info('Debug !!')
    Logger.info('Info !!')
    Logger.warning('Warning !!')
    Logger.error('Error !!')
    Logger.critical('Critical !!')

    xx()
