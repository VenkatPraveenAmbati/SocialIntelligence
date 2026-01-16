export default function Home() {
  return (
    <div className="card">
      <h1>Demo Flow</h1>
      <ol>
        <li>Go to <b>Companies</b> and create a company (e.g., openai.com)</li>
        <li>Click <b>Run Discovery</b> to rank subreddits and ingest top 5</li>
        <li>Browse <b>Communities</b>, <b>Entities</b>, and <b>Graph</b></li>
      </ol>
      <p className="muted">
        Note: Reddit public endpoints can rate-limit. For production, add retries/backoff and caching.
      </p>
    </div>
  );
}
