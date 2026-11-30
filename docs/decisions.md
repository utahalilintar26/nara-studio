# Keputusan Teknis Tahap 0

Status keputusan: **FINAL — disetujui sebagai baseline implementasi**  
Sumber kebutuhan: `prd.md` dan persetujuan pengguna pada 2026-11-30.

## Stack dan pin versi

Versi berikut dipilih untuk implementasi awal dan dikunci eksplisit. Tag image diverifikasi tersedia saat keputusan dibuat; dependency Python dan npm akan dikunci juga melalui `uv.lock` dan `package-lock.json`.

| Komponen | Versi / pilihan |
|---|---|
| Node.js image | `node:24.20.0-alpine3.23` |
| Python image | `python:3.13.18-slim` |
| PostgreSQL + pgvector image | `pgvector/pgvector:0.8.7-pg17` |
| n8n image | `n8nio/n8n:2.50.3` |
| React / React DOM | `19.3.1` |
| Vite | `8.4.0` |
| TypeScript | `7.0.2` |
| Tailwind CSS / Vite plugin | `4.3.5` |
| React Router | `8.5.3` |
| TanStack Query | `5.108.4` |
| Zod | `4.6.7` |
| React Hook Form | Tidak ditambahkan pada foundation; evaluasi ketika form domain dibangun. |
| FastAPI | `0.165.0` |
| Uvicorn | `0.55.0` |
| SQLAlchemy | `2.1.9`, synchronous |
| Alembic | `1.20.1` |
| psycopg2-binary | `2.9.13` |
| Pydantic / pydantic-settings | `2.14.4` / `2.16.3` |
| pgvector Python | `0.5.1` |
| OpenAI Python SDK | `3.60.0`, ditambahkan untuk Agent Runtime Tahap 3 |
| Python lock tool | `uv 0.13.10` |

Dependency langsung dipin exact-version di manifest. `uv.lock` dan `package-lock.json` mengunci graph transitive agar instalasi dapat direproduksi. Versi image sengaja tidak memakai tag `latest`.

## Persistensi, database, dan pgvector

- Satu service PostgreSQL `17` memakai image pgvector `0.8.7`; data Postgres berada di named volume.
- Database aplikasi `nara` menggunakan role `nara_app`; database n8n `nara_n8n` menggunakan role `n8n`.
- Role `n8n` tidak diberi izin connect ke database aplikasi maupun akses ke schema aplikasi. Kedua database dan password tetap terpisah walau berada pada server PostgreSQL yang sama.
- Init SQL berjalan oleh superuser container. Karena pemasangan extension memerlukan privilege yang tidak diberikan kepada role aplikasi, init database memasang extension `vector` sebelum migration. Migration Alembic awal tetap mendeklarasikan `CREATE EXTENSION IF NOT EXISTS vector` agar requirement extension tercatat dan diverifikasi dalam riwayat migration.
- Tabel `memories` memiliki kolom `embedding` bertipe `vector` tanpa dimensi dan tanpa index. Provider embedding, dimensi tetap, dan strategi retrieval ditunda sampai ada keputusan khusus.
- Timestamp memakai `TIMESTAMPTZ`; kolom vector disimpan dalam PostgreSQL, bukan embedding buatan atau data media.

## Biaya AI dan data awal kanonis

- Tabel `ai_pricing` menyimpan konfigurasi tarif JSONB dengan field `provider`, `model`, `input_per_1k`, `output_per_1k`, `currency`, dan `effective_from`. Tidak ada tarif yang di-hardcode sebagai harga provider.
- Mata uang default adalah USD; `display_currency` dapat dikonfigurasi melalui settings. Setiap `agent_run` menyimpan snapshot tarif dan token yang dipakai untuk menghitung biaya historis.
- Seed awal karakter hanya mencakup nama, `character_code`, dan status `Draft`: Nara, Piko, Momo, Lumi. Detail visual/personality tetap null sampai ada referensi yang disetujui. UI menjelaskan status sebagai “Draft — menunggu referensi”.

## Kontrak API dan workflow

- G1 — Bentuk error konsisten: `{"error":{"code":"...","message":"...","details":null,"request_id":"..."}}`.
- G2 — Route `/api/v1/internal/*` dilindungi header `X-Internal-Key`, dibandingkan dengan nilai dari environment. Secret kosong/tidak tersedia harus menolak akses internal.
- G3 — Tabel `idempotency_keys`: key, endpoint, request hash, response snapshot, expiry. TTL 24 jam. Berlaku untuk `POST /api/v1/episodes/{id}/produce` dan `POST /api/v1/internal/agent-runs`.
- G4 — State machine episode dan task eksplisit; validasi transisi berada pada service layer, bukan di route.
- G5 — Relasi task satu-ke-banyak agent runs. Retry teknis membuat run baru dengan `retry_of_run_id`; revisi QC membuat run baru dengan `revision_cycle` bernilai 1–3.
- G6 — `workflow_events` merekam event domain yang ditulis backend dan event orkestrasi dari n8n; semua baris menyertakan `origin`.
- G7 — File aset disimpan pada `data/assets/{project_id}/{category}/{uuid}.{ext}`; database menyimpan metadata/lokasi, bukan binary.
- G8 — Prompt disimpan sebagai file `apps/api/app/agents/prompts/{agent}/{version}.md`; hash prompt direkam pada `agent_runs.prompt_hash`.
- n8n mengatur urutan workflow. API/backend tetap pemilik state domain, validasi, pemanggilan provider, dan persistensi. n8n memanggil backend melalui jaringan internal Compose, bukan mengakses schema aplikasi secara langsung.

## Format dan cakupan implementasi

- API menggunakan prefix `/api/v1`; endpoint health tetap `/health`. Vite meneruskan `/api/*` ke FastAPI untuk komunikasi browser lokal.
- Docker Compose menyediakan frontend, FastAPI, PostgreSQL+pgvector, dan n8n; port host hanya di-bind ke loopback.
- Secret disediakan melalui `.env` lokal yang di-ignore dari version control. `.env.example` hanya berisi nama variable dan placeholder.
- Tahap 1 hanya menyediakan UI foundation yang berfungsi untuk memeriksa status backend/database. Modul produksi lain akan dibuat pada fase berikutnya, bukan ditampilkan sebagai fitur palsu.
- Provider/model embedding dan dimensi tetap ditunda sampai kebutuhan retrieval ditetapkan; Tahap 1 tidak membuat embedding atau index vector berukuran tetap.
- Tarif AI disimpan sebagai konfigurasi data, bukan daftar harga provider yang di-hardcode. Nilai tarif aktual dimasukkan melalui seed/config terkontrol; mata uang tampilan default USD.
- Detail visual dan personality Character Bible tetap kosong sampai referensi disetujui. Nama karakter awal tidak dianggap sebagai spesifikasi kanonis.
- Multi-user, publikasi otomatis, pembuatan video end-to-end, dan fitur lain di luar MVP tidak termasuk implementasi Tahap 0–1.

Semua keputusan Tahap 0 untuk cakupan implementasi ini telah ditetapkan. Hal-hal yang ditunda di atas adalah batas scope yang disengaja, bukan keputusan terbuka untuk Tahap 0–1.
