from prometheus_client import Counter, Histogram, Gauge
import time
from functools import wraps
from typing import Callable
import logging

logger = logging.getLogger(__name__)

# Prometheus指标
REQUEST_COUNT = Counter(
    'customer_service_requests_total',
    'Total number of requests',
    ['agent_type', 'status']
)

REQUEST_DURATION = Histogram(
    'customer_service_request_duration_seconds',
    'Request duration in seconds',
    ['agent_type']
)

ACTIVE_SESSIONS = Gauge(
    'customer_service_active_sessions',
    'Number of active sessions'
)

RETRIEVAL_COUNT = Counter(
    'customer_service_retrievals_total',
    'Total number of retrievals',
    ['domain', 'status']
)


def track_request(agent_type: str):
    """追踪请求的装饰器"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            status = "success"

            try:
                result = await func(*args, **kwargs)
                return result
            except Exception as e:
                status = "error"
                logger.error(f"Error in {func.__name__}: {e}")
                raise
            finally:
                duration = time.time() - start_time
                REQUEST_COUNT.labels(agent_type=agent_type, status=status).inc()
                REQUEST_DURATION.labels(agent_type=agent_type).observe(duration)

        return wrapper
    return decorator


def track_retrieval(domain: str):
    """追踪检索的装饰器"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            status = "success"
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                status = "error"
                raise
            finally:
                RETRIEVAL_COUNT.labels(domain=domain, status=status).inc()

        return wrapper
    return decorator