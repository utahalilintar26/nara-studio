import { useQuery } from "@tanstack/react-query";

import { fetchHealth } from "../lib/health";

export function StudioStatusPage() {
  const health = useQuery({
    queryKey: ["studio-health"],
    queryFn: fetchHealth,
    refetchInterval: 10_000,
  });

  const isReady = health.isSuccess;

  return (
    <main className="studio-shell">
      <header className="topbar">
        <a aria-label="Nara & Kawan Semesta Studio home" className="brand" href="/">
          <span aria-hidden="true" className="brand-mark">
            N
          </span>
          <span className="brand-copy">
            <strong>Nara & Kawan Semesta</strong>
            <span>AI Animation Studio</span>
          </span>
        </a>
        <span className="environment-label">LOCAL STUDIO</span>
      </header>

      <section aria-labelledby="page-title" className="status-content">
        <div className="eyebrow">STUDIO FOUNDATION</div>
        <h1 id="page-title">Semua berawal dari sini.</h1>
        <p className="intro">
          Fondasi studio lokal siap diperiksa. Koneksi layanan diperbarui otomatis.
        </p>

        <section aria-label="Service status" className="service-card">
          <div className="card-heading">
            <div>
              <span className="eyebrow">SYSTEM READINESS</span>
              <h2>Koneksi layanan</h2>
            </div>
            <span className={`status-pill ${isReady ? "is-ready" : "is-waiting"}`}>
              <span aria-hidden="true" className="status-dot" />
              {health.isLoading ? "Memeriksa" : isReady ? "Siap" : "Perlu perhatian"}
            </span>
          </div>

          <div className="service-list">
            <ServiceRow
              label="Backend API"
              status={health.isSuccess ? "Terhubung" : health.isLoading ? "Memeriksa" : "Tidak terhubung"}
              ready={health.isSuccess}
            />
            <ServiceRow
              label="PostgreSQL"
              status={
                health.isSuccess
                  ? "Terhubung"
                  : health.isLoading
                    ? "Memeriksa"
                    : "Belum tersedia"
              }
              ready={health.isSuccess}
            />
          </div>

          {health.isError && (
            <div className="error-panel" role="alert">
              <p>{health.error.message}</p>
              <button className="retry-button" onClick={() => void health.refetch()} type="button">
                Coba lagi
              </button>
            </div>
          )}

          {health.data && (
            <p className="request-id">
              Request ID <code>{health.data.request_id}</code>
            </p>
          )}
        </section>

        <p className="foundation-note">
          Halaman ini hanya menampilkan kesiapan layanan. Modul produksi akan hadir setelah
          fondasi terverifikasi.
        </p>
      </section>
    </main>
  );
}

function ServiceRow({
  label,
  status,
  ready,
}: {
  label: string;
  status: string;
  ready: boolean;
}) {
  return (
    <div className="service-row">
      <div className="service-name">
        <span aria-hidden="true" className={`service-icon ${ready ? "is-ready" : ""}`}>
          {ready ? "✓" : "·"}
        </span>
        <span>{label}</span>
      </div>
      <span className="service-status">{status}</span>
    </div>
  );
}
