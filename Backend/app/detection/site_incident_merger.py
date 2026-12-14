from collections import defaultdict


def merge_site_incidents(incidents):
    grouped = defaultdict(list)

    for incident in incidents:
        site_id = incident.get("site_id")

        if not site_id:
            raise ValueError("Every incident must have a site_id")

        grouped[site_id].append(dict(incident))

    merged = []

    for site_id, site_incidents in grouped.items():
        site_incidents.sort(key=lambda item: item["start_ts"])

        current = None

        for incident in site_incidents:
            if current is None:
                current = {
                    "site_id": site_id,
                    "start_ts": incident["start_ts"],
                    "end_ts": incident["end_ts"],
                    "cell_ids": set(incident.get("cell_ids", [
                        incident.get("cell_id")
                    ])),
                }
                current["cell_ids"].discard(None)
                continue

            if incident["start_ts"] <= current["end_ts"]:
                current["end_ts"] = max(
                    current["end_ts"],
                    incident["end_ts"],
                )
                current["cell_ids"].update(
                    incident.get("cell_ids", [
                        incident.get("cell_id")
                    ])
                )
                current["cell_ids"].discard(None)
            else:
                current["cell_ids"] = sorted(current["cell_ids"])
                merged.append(current)

                current = {
                    "site_id": site_id,
                    "start_ts": incident["start_ts"],
                    "end_ts": incident["end_ts"],
                    "cell_ids": set(incident.get("cell_ids", [
                        incident.get("cell_id")
                    ])),
                }
                current["cell_ids"].discard(None)

        if current is not None:
            current["cell_ids"] = sorted(current["cell_ids"])
            merged.append(current)

    return sorted(
        merged,
        key=lambda item: (item["start_ts"], item["site_id"]),
    )