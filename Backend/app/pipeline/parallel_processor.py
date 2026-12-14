
from app.pipeline.worker_manager import WorkerManager
from app.pipeline.traffic_worker import TrafficWorker
from app.pipeline.mongo_writer import MongoBatchWriter
from app.pipeline.result_handler import ResultHandler


def process_staged_readings(
    staged_handler,
    worker_count=4,
    collection=None,
    batch_size=1000,
):
    if worker_count < 1:
        raise ValueError("worker_count must be at least 1")

    mongo_writer = None

    if collection is not None:
        mongo_writer = MongoBatchWriter(
            collection,
            batch_size=batch_size,
        )

    result_handler = ResultHandler(mongo_writer)

    manager = WorkerManager(
        worker_count,
        TrafficWorker(),
    )

    try:
        manager.start()

        for row in staged_handler.iter_sorted():
            manager.submit(row)

        manager.finish(
            result_handler=result_handler,
        )

        return result_handler.finish()

    except Exception:
        try:
            manager.close()
        except Exception:
            pass
        raise
