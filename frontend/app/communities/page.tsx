"use client";
import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Communities() {
  const [companyId, setCompanyId] = useState("1");
  const [rows, setRows] = useState<any[]>([]);

  async function load() {
    const res = await fetch(`${API}/companies/${companyId}/communities`);
    const data = await res.json();
    setRows(data);
  }

  useEffect(() => { load(); }, []);

  return (
    <div className="card">
      <h2>Ranked Communities</h2>
      <div className="row">
        <label>Company ID</label>
        <input value={companyId} onChange={(e) => setCompanyId(e.target.value)} style={{ width: 120 }} />
        <button onClick={load}>Refresh</button>
      </div>

      <table className="table">
        <thead>
          <tr>
            <th>Subreddit</th>
            <th>Business Value</th>
            <th>Topic</th>
            <th>Mentions</th>
            <th>Engagement</th>
            <th>Audience</th>
            <th>Freshness</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              <td>r/{r.subreddit.name}</td>
              <td>{r.business_value.toFixed(3)}</td>
              <td>{r.topic_match.toFixed(2)}</td>
              <td>{r.mention_score.toFixed(2)}</td>
              <td>{r.engagement_score.toFixed(2)}</td>
              <td>{r.audience_score.toFixed(2)}</td>
              <td>{r.freshness_score.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className="muted">
        Business Value = 0.30 Topic + 0.25 Mentions + 0.20 Engagement + 0.15 Audience + 0.10 Freshness
      </p>
    </div>
  );
}
