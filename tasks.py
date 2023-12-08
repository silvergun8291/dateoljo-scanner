from app import celery
from services.scanner import scanning

@celery.task
def async_scan(plugin_path, deep_scan):
    result = scanning.main(plugin_path, deep_scan)
    return 0