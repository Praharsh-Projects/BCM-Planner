import { useEffect, useState } from "react";

export default function PlanView({ client, apiBase, token }) {
  const [assets, setAssets] = useState([]);
  const [plans, setPlans] = useState([]);
  const [assetId, setAssetId] = useState("");
  const [status, setStatus] = useState("draft");
  const [steps, setSteps] = useState('[{"title": "Activate incident team", "details": "Open bridge call within 15 minutes"}]');
  const [message, setMessage] = useState("");

  const load = async () => {
    const [assetsData, plansData] = await Promise.all([client.get("/assets"), client.get("/plans")]);
    setAssets(assetsData);
    setPlans(plansData);
  };

  useEffect(() => {
    load().catch(() => setMessage("Failed to load plan view"));
  }, []);

  const savePlan = async (event) => {
    event.preventDefault();
    setMessage("");

    try {
      await client.post("/plans", {
        asset_id: Number(assetId),
        status,
        steps_json: JSON.parse(steps)
      });
      await load();
      setMessage("Plan saved");
    } catch {
      setMessage("Plan save failed. Ensure JSON is valid.");
    }
  };

  const downloadPdf = async (currentAssetId) => {
    const response = await fetch(`${apiBase}/plans/${currentAssetId}/pdf`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    if (!response.ok) {
      setMessage("PDF export failed");
      return;
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `asset_${currentAssetId}_recovery_plan.pdf`;
    anchor.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <section className="panel">
      <h2>Recovery Plan Generator</h2>
      <form className="grid-form" onSubmit={savePlan}>
        <select value={assetId} onChange={(e) => setAssetId(e.target.value)}>
          <option value="">Select asset</option>
          {assets.map((asset) => (
            <option key={asset.id} value={asset.id}>{asset.name}</option>
          ))}
        </select>
        <input value={status} onChange={(e) => setStatus(e.target.value)} placeholder="Status" />
        <textarea value={steps} onChange={(e) => setSteps(e.target.value)} rows={6} />
        <button type="submit">Save plan</button>
      </form>
      {message ? <p>{message}</p> : null}

      <ul>
        {plans.map((plan) => (
          <li key={plan.id}>
            Asset {plan.asset_id} | {plan.status}
            <button onClick={() => downloadPdf(plan.asset_id)}>Export PDF</button>
          </li>
        ))}
      </ul>
    </section>
  );
}
