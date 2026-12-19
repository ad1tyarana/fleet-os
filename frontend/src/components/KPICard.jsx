export default function KPICard({ title, value, subtitle, color = "#3b82f6" }) {
  return (
    <div className="kpi-card" style={{ "--card-accent": color }}>
      <span className="kpi-label">{title}</span>
      <span className="kpi-value">{value ?? "—"}</span>
      {subtitle && <span className="kpi-sub">{subtitle}</span>}
    </div>
  );
}
