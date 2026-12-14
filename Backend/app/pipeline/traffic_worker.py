
class TrafficWorker:
    """
    Processes KPI readings in chronological order.
    Each worker maintains its own previous counter per cell.
    """

    def __init__(self):
        self.previous_counters = {}

    def __call__(self, row: dict) -> dict:
        cell_id = row["cell_id"]
        current_counter = int(row["dl_bytes_total"])

        previous_counter = self.previous_counters.get(cell_id)

        # First reading: traffic is 0.
        if previous_counter is None:
            traffic_bytes = 0

        # Counter reset: current counter becomes the traffic.
        elif current_counter < previous_counter:
            traffic_bytes = current_counter

        # Normal case: calculate difference.
        else:
            traffic_bytes = current_counter - previous_counter

        self.previous_counters[cell_id] = current_counter

        result = row.copy()
        result["traffic_bytes"] = traffic_bytes
        result["traffic_gb"] = traffic_bytes / 1_000_000_000

        return result
