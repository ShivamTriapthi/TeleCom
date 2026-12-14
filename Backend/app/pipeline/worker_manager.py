
import hashlib
import multiprocessing
from queue import Empty


def get_worker_index(cell_id: str, worker_count: int) -> int:
    """
    Assign the same cell to the same worker.
    """

    if worker_count < 1:
        raise ValueError("worker_count must be at least 1")

    cell_hash = hashlib.sha256(
        cell_id.encode("utf-8")
    ).hexdigest()

    return int(cell_hash, 16) % worker_count


def worker_process(worker_id, input_queue, output_queue, processor):
    """
    Worker process that handles incoming rows.
    """

    while True:
        row = input_queue.get()

        if row is None:
            break

        try:
            result = processor(row)

            output_queue.put({
                "status": "success",
                "worker_id": worker_id,
                "result": result
            })

        except Exception as error:
            output_queue.put({
                "status": "error",
                "worker_id": worker_id,
                "cell_id": row.get("cell_id"),
                "error": str(error)
            })


class WorkerManager:

    def __init__(self, worker_count=4, processor=None):

        if worker_count < 1:
            raise ValueError("worker_count must be at least 1")

        if processor is None:
            raise ValueError("Processor function is required")

        self.worker_count = worker_count
        self.processor = processor

        self.context = multiprocessing.get_context()

        self.input_queues = [
            self.context.Queue()
            for _ in range(worker_count)
        ]

        self.output_queue = self.context.Queue()

        self.processes = []

        self.submitted = 0
        self.completed = 0
        self.started = False

    def start(self):

        if self.started:
            raise RuntimeError("Workers already started")

        for worker_id in range(self.worker_count):

            process = self.context.Process(
                target=worker_process,
                args=(
                    worker_id,
                    self.input_queues[worker_id],
                    self.output_queue,
                    self.processor
                )
            )

            process.start()
            self.processes.append(process)

        self.started = True

    def submit(self, row):

        if not self.started:
            raise RuntimeError("Start workers before submitting rows")

        worker_id = get_worker_index(
            row["cell_id"],
            self.worker_count
        )

        self.input_queues[worker_id].put(row)

        self.submitted += 1

    def get_result(self, timeout=30):

        try:
            result = self.output_queue.get(timeout=timeout)
            self.completed += 1
            return result

        except Empty:
            raise TimeoutError("Worker result was not received")

    def finish(self, result_handler=None):

        if not self.started:
            return []

        # Tell every worker to stop after processing queued rows.
        for input_queue in self.input_queues:
            input_queue.put(None)

        results = []
        errors = []

        # Collect results before joining workers.
        while self.completed < self.submitted:

            result = self.get_result()

            if result["status"] == "error":
                errors.append(result)
            elif result_handler is not None:
                result_handler(result["result"])
            else:
                results.append(result["result"])

        for process in self.processes:
            process.join()

        self._cleanup_queues()
        self.started = False

        if errors:
            raise RuntimeError(
                f"Worker processing errors: {errors[:5]}"
            )

        return results

    def close(self):
        return self.finish()

    def _cleanup_queues(self):

        for input_queue in self.input_queues:
            input_queue.close()
            input_queue.join_thread()

        self.output_queue.close()
        self.output_queue.join_thread()
