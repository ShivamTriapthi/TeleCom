/**
 * Loading spinner used for full-panel and inline loading states.
 * @param {{ label?: string, size?: "sm"|"md" }} props
 */
const LoadingSpinner = ({ label = "Loading data…", size = "md" }) => (
  <div className={`spinner${size === "sm" ? " spinner--sm" : ""}`}>
    <div className="spinner__ring" />
    {size !== "sm" && label ? (
      <span className="spinner__text">{label}</span>
    ) : null}
  </div>
);

export default LoadingSpinner;
