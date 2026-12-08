"""Centralized logging configuration for OpenSource Scout."""
import logging
import sys


def configure_logging(level: int = logging.INFO) -> None:
    """Configure root logger once so INFO logs appear in console and cloud logs."""
    root = logging.getLogger()
    if root.handlers:
        return
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    root.setLevel(level)
    root.addHandler(handler)