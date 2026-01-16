"use client";
import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function Graph() {
  const [edges, setEdges] = useState<any[]>([]);

  async function load() {
    const res = await fetch(`${API}/graph/edges`);
    setEdges(await res.json());
  }

  useEffect(() => { load(); }, []);

  return (
    <div className="card">
      <h2>Relationships (Edges)</h2>
      <button onClick={load}>Refresh</button>

      <table className="table">
        <thead>
          <tr>
            <th>Subject</th>
            <th>Predicate</th>
            <th>Object</th>
            <th>Confidence</th>
          </tr>
        </thead>
        <tbody>
          {edges.map((e) => (
            <tr key={e.id}>
              <td>{e.subject?.canonical_name ?? e.subject_entity_id}</td>
              <td><b>{e.predicate}</b></td>
              <td>{e.object?.canonical_name ?? e.object_entity_id}</td>
              <td>{Number(e.confidence).toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className="muted">
        Relationship inference is a baseline rule-based demo. You can improve it with an LLM extractor later.
      </p>
    </div>
  );
}
