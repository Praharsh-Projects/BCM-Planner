import { useEffect, useState } from "react";

const initialAsset = {
  name: "",
  type: "service",
  criticality_tier: "tier_1",
  owner: "",
  rto_hours: 4,
  rpo_hours: 1,
  status: "active"
};

export default function AssetRegistry({ client }) {
  const [assets, setAssets] = useState([]);
  const [form, setForm] = useState(initialAsset);
  const [message, setMessage] = useState("");

  const loadAssets = async () => {
    const data = await client.get("/assets");
    setAssets(data);
  };

  useEffect(() => {
    loadAssets().catch(() => setMessage("Failed to load assets"));
  }, []);

  const submit = async (event) => {
    event.preventDefault();
    setMessage("");
    try {
      await client.post("/assets", {
        ...form,
        rto_hours: Number(form.rto_hours),
        rpo_hours: Number(form.rpo_hours)
      });
      setForm(initialAsset);
      await loadAssets();
      setMessage("Asset created");
    } catch {
      setMessage("Asset creation failed")
    }
  };

  return (
    <section className="panel">
      <h2>Asset Registry</h2>
      <form className="grid-form" onSubmit={submit}>
        <input placeholder="Asset name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        <input placeholder="Type" value={form.type} onChange={(e) => setForm({ ...form, type: e.target.value })} />
        <input placeholder="Criticality tier" value={form.criticality_tier} onChange={(e) => setForm({ ...form, criticality_tier: e.target.value })} />
        <input placeholder="Owner" value={form.owner} onChange={(e) => setForm({ ...form, owner: e.target.value })} />
        <input type="number" placeholder="RTO" value={form.rto_hours} onChange={(e) => setForm({ ...form, rto_hours: e.target.value })} />
        <input type="number" placeholder="RPO" value={form.rpo_hours} onChange={(e) => setForm({ ...form, rpo_hours: e.target.value })} />
        <button type="submit">Add asset</button>
      </form>
      {message ? <p>{message}</p> : null}

      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Tier</th>
            <th>Owner</th>
            <th>RTO</th>
            <th>RPO</th>
          </tr>
        </thead>
        <tbody>
          {assets.map((asset) => (
            <tr key={asset.id}>
              <td>{asset.id}</td>
              <td>{asset.name}</td>
              <td>{asset.criticality_tier}</td>
              <td>{asset.owner}</td>
              <td>{asset.rto_hours}</td>
              <td>{asset.rpo_hours}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  );
}
