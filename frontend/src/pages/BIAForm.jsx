import { useEffect, useState } from "react";

export default function BIAForm({ client }) {
  const [assets, setAssets] = useState([]);
  const [records, setRecords] = useState([]);
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({
    asset_id: "",
    scenario: "Data center power outage",
    financial_impact: 20,
    operational_impact: 25,
    reputational_impact: 10
  });

  const load = async () => {
    const [assetsData, biaData] = await Promise.all([client.get("/assets"), client.get("/bia")]);
    setAssets(assetsData);
    setRecords(biaData);
  };

  useEffect(() => {
    load().catch(() => setMessage("Failed to load BIA data"));
  }, []);

  const submit = async (event) => {
    event.preventDefault();
    setMessage("");

    try {
      await client.post("/bia", {
        ...form,
        asset_id: Number(form.asset_id),
        financial_impact: Number(form.financial_impact),
        operational_impact: Number(form.operational_impact),
        reputational_impact: Number(form.reputational_impact)
      });
      await load();
      setMessage("Impact assessment saved");
    } catch {
      setMessage("Unable to save impact assessment")
    }
  };

  return (
    <section className="panel">
      <h2>Business Impact Analysis</h2>
      <form className="grid-form" onSubmit={submit}>
        <select value={form.asset_id} onChange={(e) => setForm({ ...form, asset_id: e.target.value })}>
          <option value="">Select asset</option>
          {assets.map((asset) => (
            <option key={asset.id} value={asset.id}>{asset.name}</option>
          ))}
        </select>
        <input value={form.scenario} onChange={(e) => setForm({ ...form, scenario: e.target.value })} placeholder="Scenario" />
        <input type="number" value={form.financial_impact} onChange={(e) => setForm({ ...form, financial_impact: e.target.value })} placeholder="Financial" />
        <input type="number" value={form.operational_impact} onChange={(e) => setForm({ ...form, operational_impact: e.target.value })} placeholder="Operational" />
        <input type="number" value={form.reputational_impact} onChange={(e) => setForm({ ...form, reputational_impact: e.target.value })} placeholder="Reputational" />
        <button type="submit">Run BIA</button>
      </form>
      {message ? <p>{message}</p> : null}

      <ul>
        {records.slice(0, 10).map((record) => (
          <li key={record.id}>
            Asset {record.asset_id}: {record.scenario} | Score {record.total_impact_score} | {record.disruption_level}
          </li>
        ))}
      </ul>
    </section>
  );
}
