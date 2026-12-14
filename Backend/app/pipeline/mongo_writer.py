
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

        for row in self.buffer:
            key = {
                "cell_id": row["cell_id"],
                "ts": row["ts"],
            }

            existing = self.collection.find_one(key)

            if existing is None:
                self.collection.replace_one(
                    key,
                    row,
                    upsert=True,
                )
                self.saved_count += 1

            elif int(row["ingest_seq"]) > int(
                existing.get("ingest_seq", -1)
            ):
                self.collection.replace_one(
                    key,
                    row,
                    upsert=False,
                )
                self.saved_count += 1

            else:
                self.skipped_count += 1

        self.buffer.clear()

    def close(self):
        self.flush()
        return self.saved_count
