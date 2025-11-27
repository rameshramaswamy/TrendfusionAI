import logging
import sys
# Requires: pip install structlog
import structlog 
import orjson

def setup_logging():
    """Configure structured logging for Enterprise observability."""
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=logging.INFO,
    )

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer(serializer=orjson.dumps) # Outputs logs as JSON lines
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
    )