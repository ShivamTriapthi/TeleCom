
from app.pipeline.processing_summary import ProcessingSummary


class ResultHandler:
    def __init__(self, mongo_writer=None):
        self.summary = ProcessingSummary()
        self.mongo_writer = mongo_writer

    def __call__(self, row):
        self.summary.add(row)

        if self.mongo_writer is not None:
            self.mongo_writer.add(row)

    def finish(self):
        if self.mongo_writer is not None:
            self.mongo_writer.flush()

        return self.summary.as_dict()
