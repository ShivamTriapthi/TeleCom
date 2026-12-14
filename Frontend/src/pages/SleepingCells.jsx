import SleepingCellTable from "../components/sleeping-cells/SleepingCellTable";

/**
 * Sleeping Cells page.
 *
 * The backend detector exists (app/detection/sleeping_cell_detector.py) but is
 * not yet exposed through a REST endpoint, so no results can be fetched. The
 * page is fully wired and renders the table/empty state instead of fabricating
 * detection results.
 */
const SleepingCells = () => (
  <div>
    <div className="page-head">
      <div>
        <h1 className="page-head__title">Sleeping Cells</h1>
        <p className="page-head__desc">
          Cells that are available but carrying abnormally low traffic —
          candidates for hardware or configuration faults.
        </p>
      </div>
    </div>

    <div className="section">
      <div className="inline-note">
        Detection results are not yet exposed by the API. The backend
        sleeping-cell detector is implemented but has no REST endpoint, so this
        screen renders its empty state until one is added.
      </div>
    </div>

    <section className="card">
      <div className="card__header">
        <div>
          <div className="card__title">Detection Results</div>
          <div className="card__subtitle">
            Cells flagged as sleeping by the detection pipeline
          </div>
        </div>
      </div>
      <SleepingCellTable rows={[]} />
    </section>
  </div>
);

export default SleepingCells;
