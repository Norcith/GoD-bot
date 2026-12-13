class ReportableError(Exception):
    """An error that should be reported to the user (meant for commands)"""


class LoggableError(Exception):
    """An error that should be logged and reported to the user if the context permits it"""


class KiaiError(LoggableError):
    pass


class Abort(Exception):
    """An exception indicating that the current process should be aborted"""
