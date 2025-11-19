"""
Centralized logging system for SOP Compliance Chatbot.
Handles all debug output without Unicode issues on Windows.
"""

import logging
import sys
from pathlib import Path


class ASCIIFormatter(logging.Formatter):
    """Custom formatter that uses ASCII-safe characters only."""
    
    LEVEL_MAP = {
        'DEBUG': '[DEBUG]',
        'INFO': '[INFO]',
        'WARNING': '[WARN]',
        'ERROR': '[ERROR]',
        'CRITICAL': '[CRIT]',
    }
    
    def format(self, record):
        # Replace level name with ASCII version
        level_name = self.LEVEL_MAP.get(record.levelname, record.levelname)
        record.levelname = level_name
        return super().format(record)


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Only configure if not already configured
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        
        # Formatter
        formatter = ASCIIFormatter(
            '[%(levelname)s] %(name)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
    
    return logger


# Module-level logger for this module
logger = get_logger(__name__)
