"use client";
import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Entities() {
  const [items, setItems] = useState<any[]>([]);

  async function load() {
    const res = await fetch(`${API}/entities`);
    setItems(await res.json());
  }

  useEffect(() => { load(); }, []);

  return (
    <div className="card">
      <h2>Entities</h2>
      <button onClick={load}>Refresh</button>

      <ul className="list">
        {items.map((e) => (
          <li key={e.id}>
            <a href={`/entity/${e.id}`}>{e.canonical_name}</a>
            <span className="pill">{e.entity_type || "—"}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
