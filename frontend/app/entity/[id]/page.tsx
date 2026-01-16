"use client";
import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_BASE || "http://localhost:8000";

export default function EntityDetail({ params }: any) {
  const id = params.id;
  const [mentions, setMentions] = useState<any[]>([]);

  useEffect(() => {
    (async () => {
      const m = await (await fetch(`${API}/entities/${id}/mentions`)).json();
      setMentions(m);
    })();
  }, [id]);

  return (
    <div className="card">
      <h2>Entity #{id}</h2>

      <h3>Mentions</h3>
      {mentions.map((m) => (
        <div className="mention" key={m.id}>
          <div className="row">
            <span className="pill">raw: {m.raw_text}</span>
            <span className="pill">confidence: {m.confidence.toFixed(2)}</span>
            <span className="pill">content_id: {m.content_id}</span>
          </div>
          <pre className="pre">{m.context}</pre>
        </div>
      ))}
    </div>
  );
}
