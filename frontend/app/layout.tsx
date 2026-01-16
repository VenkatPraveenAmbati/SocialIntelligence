import "../styles/globals.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="container">
          <header className="header">
            <div className="brand">Social Intelligence Engine (Demo)</div>
            <nav className="nav">
              <a href="/">Home</a>
              <a href="/companies">Companies</a>
              <a href="/communities">Communities</a>
              <a href="/entities">Entities</a>
              <a href="/graph">Graph</a>
            </nav>
          </header>
          <main className="main">{children}</main>
        </div>
      </body>
    </html>
  );
}
