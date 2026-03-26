import { useEffect, useState } from "react";
import { Bar } from "react-chartjs-2";
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  Tooltip
} from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement, Legend, Tooltip);

export default function Dashboard({ client }) {
  const [data, setData] = useState(null);

  useEffect(() => {
    client.get("/dashboard").then(setData).catch(() => setData(null));
  }, [client]);

  if (!data) return <section className="panel"><h2>Dashboard</h2><p>Loading dashboard...</p></section>;

  const tierLabels = Object.keys(data.tier_breakdown || {});
  const tierValues = Object.values(data.tier_breakdown || {});

  const chartData = {
    labels: tierLabels,
    datasets: [
      {
        label: "Assets by Criticality Tier",
        data: tierValues,
        backgroundColor: "rgba(22, 163, 74, 0.75)"
      }
    ]
  };

  return (
    <section className="panel">
      <h2>Resilience Dashboard</h2>
      <div className="stats-grid">
        <article><h3>Assets</h3><p>{data.assets_total}</p></article>
        <article><h3>Plans</h3><p>{data.plans_total}</p></article>
        <article><h3>Coverage %</h3><p>{data.plan_coverage_percent}</p></article>
        <article><h3>Exercises</h3><p>{data.exercise_logs_total}</p></article>
      </div>
      <Bar data={chartData} />
      <p>RTO breaches (&gt;24h): {data.rto_breaches} | RPO breaches (&gt;4h): {data.rpo_breaches}</p>
    </section>
  );
}
