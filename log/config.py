import logging
import sys


def log_config():
    class NoTracebackFormatter(logging.Formatter):
        def formatException(self, ei):
            return ""

        def formatStack(self, si):
            return ""

        def format(self, record):
            record.exc_text = None
            return super().format(record)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Full traceback
    file_handler = logging.FileHandler("log/app.log")
    file_formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    # Simple message
    console_handler = logging.StreamHandler(sys.stderr)
    console_formatter = NoTracebackFormatter("%(levelname)s: %(message)s")
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)

    logging.getLogger("stanza").disabled = True
    logging.getLogger("argostranslate.utils").disabled = True

    return logger
