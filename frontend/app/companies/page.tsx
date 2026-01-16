"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Companies() {
  const [domain, setDomain] = useState("openai.com");
  const [companyId, setCompanyId] = useState<number | null>(null);
  const [log, setLog] = useState<any>(null);

  async function createCompany() {
    const res = await fetch(`${API}/companies`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ domain })
    });
    const data = await res.json();
    setCompanyId(data.id);
    setLog(data);
  }

  async function runDiscovery() {
    if (!companyId) return;
    const res = await fetch(`${API}/companies/${companyId}/run_discovery`, { method: "POST" });
    const data = await res.json();
    setLog(data);
  }

  return (
    <div className="grid">
      <div className="card">
        <h2>Create Company</h2>
        <label>Company domain</label>
        <input value={domain} onChange={(e) => setDomain(e.target.value)} />
        <div className="row">
          <button onClick={createCompany}>Create</button>
          <button onClick={runDiscovery} disabled={!companyId}>Run Discovery</button>
        </div>
        <p className="muted">Company ID: {companyId ?? "—"}</p>
      </div>

      <div className="card">
        <h2>Output</h2>
        <pre className="pre">{log ? JSON.stringify(log, null, 2) : "Create a company, then run discovery."}</pre>
      </div>
    </div>
  );
}
