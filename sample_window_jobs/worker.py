from .domain import window_result
from .queue_config import TASK_NAME, queue

celery = queue()


@celery.task(name=TASK_NAME)
def calculate(reference, samples, width):
    return window_result(reference, samples, width)
