
from pymongo import ReplaceOne


class MongoBatchWriter:
    def __init__(self, collection, batch_size=1000):
        if batch_size < 1:
            raise ValueError("batch_size must be at least 1")

        self.collection = collection
        self.batch_size = batch_size
        self.buffer = []
        self.saved_count = 0
        self.skipped_count = 0

    def add(self, row):
        self.buffer.append(row.copy())

        if len(self.buffer) >= self.batch_size:
            self.flush()

    def flush(self):
        if not self.buffer:
            return

        operations = []

        for row in self.buffer:
            key = {
                "cell_id": row["cell_id"],
                "ts": row["ts"],
            }

            operations.append(
                ReplaceOne(
                    key,
                    row,
                    upsert=True,
                )
            )

        result = self.collection.bulk_write(
            operations,
            ordered=False,
        )

        processed = (
            result.upserted_count + result.modified_count
        )

        self.saved_count += processed
        self.skipped_count += len(operations) - processed

        self.buffer.clear()

    def close(self):
        self.flush()
        return self.saved_count
