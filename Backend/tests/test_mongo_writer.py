
from app.pipeline.mongo_writer import MongoBatchWriter


class FakeCollection:
    def __init__(self):
        self.documents = {}

    def find_one(self, query):
        key = (query["cell_id"], query["ts"])
        document = self.documents.get(key)

        return document.copy() if document else None

    def replace_one(self, query, document, upsert=False):
        key = (query["cell_id"], query["ts"])

        if upsert or key in self.documents:
            self.documents[key] = document.copy()


def test_mongo_writer_batch_save():
    collection = FakeCollection()
    writer = MongoBatchWriter(collection, batch_size=2)

    writer.add({
        "cell_id": "CELL001",
        "ts": "2026-12-07T00:00:00Z",
        "ingest_seq": 100,
        "traffic_bytes": 100,
    })

    assert len(collection.documents) == 0

    writer.add({
        "cell_id": "CELL002",
        "ts": "2026-12-07T00:00:00Z",
        "ingest_seq": 200,
        "traffic_bytes": 200,
    })

    assert len(collection.documents) == 2

    writer.add({
        "cell_id": "CELL001",
        "ts": "2026-12-07T00:00:00Z",
        "ingest_seq": 300,
        "traffic_bytes": 300,
    })

    saved = writer.close()

    assert saved == 3
    assert len(collection.documents) == 2

    key = ("CELL001", "2026-12-07T00:00:00Z")

    assert collection.documents[key]["ingest_seq"] == 300
    assert collection.documents[key]["traffic_bytes"] == 300


def test_lower_ingest_seq_is_ignored():
    collection = FakeCollection()
    writer = MongoBatchWriter(collection, batch_size=1)

    writer.add({
        "cell_id": "CELL001",
        "ts": "2026-12-07T00:00:00Z",
        "ingest_seq": 300,
        "traffic_bytes": 300,
    })

    writer.add({
        "cell_id": "CELL001",
        "ts": "2026-12-07T00:00:00Z",
        "ingest_seq": 100,
        "traffic_bytes": 100,
    })

    writer.close()

    key = ("CELL001", "2026-12-07T00:00:00Z")

    assert collection.documents[key]["ingest_seq"] == 300
    assert collection.documents[key]["traffic_bytes"] == 300
