"""
logger
ICS4U
Kenneth Chen
June 2023
Description: Provides custom logging functionality
"""

# Support new str.format syntax in log messages
#
# Based on: “Logging cookbook,” Python documentation, https://docs.python.org/3/howto/logging-cookbook.html#use-of-alternative-formatting-styles (accessed Jun. 2, 2023). 
#
# It's worth noting that this implementation has problems if key words
# used for brace substitution include level, msg, args, exc_info,
# extra or stack_info. These are argument names used by the log method
# of Logger. If you need to one of these names then modify process to
# exclude these names or just remove log_kwargs from the _log call. On
# a further note, this implementation also silently ignores misspelled
# keywords meant for the Logger (eg. ectra).
#

import logging

class NewStyleLogMessage(object):
    def __init__(self, message, *args, **kwargs):
        """
        Initializes instance of NewStyleLogMessage
        Args:
            message (str):  log message string
            *args (optional)
            **kwargs (optional)
        """
        self.message = message
        self.args = args
        self.kwargs = kwargs

    def __str__(self):
        """Operator overload for printing"""
        args = (i() if callable(i) else i for i in self.args)
        kwargs = dict((k, v() if callable(v) else v)
                      for k, v in self.kwargs.items())

        return self.message.format(*args, **kwargs)

class StyleAdapter(logging.LoggerAdapter):
    def __init__(self, logger, extra=None):
        """
        Initializes an instance of StyleAdapter
        Args:
            logger (logging.Logger): The logger object to be adapted
            extra (dict): Extra contextual information to be included in log records
        """
        super(StyleAdapter, self).__init__(logger, extra or {})

    def log(self, level, msg, *args, **kwargs):
        """
        Logs a message with the specified level
        Args:
            level (int): The log level (e.g., logging.DEBUG, logging.INFO)
            msg (str): The log message string
            *args
            **kwargs
        """
        if self.isEnabledFor(level):
            msg, log_kwargs = self.process(msg, kwargs)
            self.logger._log(level, NewStyleLogMessage(msg, *args, **kwargs), (), **log_kwargs)

logger = StyleAdapter(logging.getLogger('project'))

# Emits "Lazily formatted log entry: 123 foo" in log
# logger.debug('Lazily formatted entry: {0} {keyword}', 123, keyword='foo')
