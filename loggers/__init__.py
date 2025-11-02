import logging

logging_format = "%(asctime)s [%(levelname)s] | %(name)s: %(message)s"
time_logging_format = "%Y-%m-%d %H:%M:%S"


def get_file_handler() -> logging.FileHandler:
    file_handler = logging.FileHandler("debug.log", "w", "utf-8")
    file_handler.setLevel(logging.WARNING)
    file_handler.setFormatter(logging.Formatter(logging_format, time_logging_format))
    return file_handler


def get_stream_handler() -> logging.StreamHandler:
    stream_handler = logging.StreamHandler()
    stream_handler.setLevel(logging.INFO)
    stream_handler.setFormatter(logging.Formatter(logging_format, time_logging_format))
    return stream_handler


def get_logger(name) -> logging.getLogger:
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.addHandler(get_file_handler())
    logger.addHandler(get_stream_handler())
    return logger
