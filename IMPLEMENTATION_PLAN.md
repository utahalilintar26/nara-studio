# Rencana Implementasi — Nara & Kawan Semesta Virtual Studio

**Sumber kebutuhan:** [prd.md](./prd.md)  
**Status:** Baseline disetujui; Tahap 0 selesai; Tahap 1 **Selesai / Runtime Verified**; Tahap 2 **selesai untuk scope yang disetujui**; Tahap 3 Bagian 1 **selesai untuk checkpoint infrastruktur**.

**Batas pekerjaan saat ini:** Berhenti setelah infrastruktur agen dan adapter provider; jangan mulai implementasi tujuh agen atau endpoint baru.

## 1. Ringkasan kebutuhan sistem

MVP adalah studio produksi animasi berbasis web untuk satu pengguna lokal. Sistem perlu mengelola proyek, karakter dan dunia kanonis, episode, agent, workflow produksi, artifact, aset lokal, pengetahuan studio, QC, log, serta estimasi biaya. Semua data produksi harus persisten dan dapat ditelusuri; eksekusi AI berjalan asinkron dan tidak menghambat respons API.

Komponen utama yang saling terintegrasi:

1. **Frontend:** React, Vite, TypeScript, Tailwind CSS; dashboard workstation desktop dengan modul produksi dan peninjauan.
2. **Backend/API:** FastAPI, Pydantic, SQLAlchemy dan Alembic; sumber kebenaran untuk aturan bisnis, validasi, persistensi, agent runtime, dan pencatatan.
3. **Database/memori:** PostgreSQL dengan pgvector; data relasional sebagai sumber kebenaran, versi untuk data kanonis, serta jalur bagi pencarian memori semantik.
4. **Agent runtime:** tujuh agent awal melalui registry dan adapter provider; output terstruktur, prompt berversi, execution log, token, dan biaya.
5. **Workflow:** n8n mengatur urutan, retry teknis, dan loop revisi QC melalui API internal FastAPI.
6. **Penyimpanan media:** filesystem lokal untuk file; database hanya menyimpan metadata, relasi, dan lokasi file.
7. **Operasional:** Docker Compose untuk menjalankan frontend, backend, PostgreSQL, dan n8n secara lokal.

### Batas MVP yang harus dipertahankan

- Tidak membangun generasi video end-to-end, Blender, TTS/voice cloning, publikasi YouTube, kolaborasi multi-user, atau seluruh 15 agent.
- Image & Video Generation Agent pada MVP menyiapkan prompt, metadata, dan alur unggah aset manual bila provider generasi media tidak tersedia.
- Tidak ada publikasi otomatis; hasil tetap menunggu tinjauan dan persetujuan pengguna.
- Sistem disiapkan agar dapat dikembangkan, tetapi abstraksi masa depan tidak boleh menunda alur MVP.

## 2. Ketergantungan dan potensi konflik teknologi

| Area | Ketergantungan / risiko kompatibilitas | Keputusan dan mitigasi yang direncanakan |
|---|---|---|
| Docker dan PostgreSQL | Versi PostgreSQL harus didukung oleh image pgvector; image n8n juga harus kompatibel dengan PostgreSQL yang dipilih. | Pilih versi stabil yang sama-sama didukung, pin versi image, dan validasi startup serta migration pada lingkungan Compose sebelum membangun fitur. |
| Basis data aplikasi dan n8n | n8n memerlukan persistensi internal. Jika berbagi database/role atau tabel aplikasi, migrasi dan hak akses dapat saling mengganggu. | Gunakan service PostgreSQL yang sama bila kompatibel, tetapi pisahkan database (atau schema bila diperlukan) dan kredensial/role untuk aplikasi dan n8n. n8n tidak mengubah tabel domain aplikasi secara langsung. |
| Workflow dan eksekusi asinkron | PRD menetapkan n8n sebagai orchestrator, sedangkan FastAPI bertanggung jawab atas logika bisnis dan agent. Tanpa batas tanggung jawab jelas, status task, retry, dan pemanggilan agent dapat terduplikasi. | FastAPI membuat task persisten dan mengembalikan respons cepat; n8n memanggil endpoint internal untuk membaca/menjalankan/menyelesaikan task. Backend menjadi otoritas status dan idempotensi; n8n mengatur urutan serta retry yang terkontrol. |
| Retry teknis vs revisi kreatif | Pengulangan request AI yang sama dapat menimbulkan biaya ganda dan menjalankan ulang tahap yang telah berhasil. | Simpan ID task/run, status dan hasil tiap tahap; bedakan retry teknis dari siklus revisi QC; batasi retry dan revisi QC sesuai PRD (maksimal tiga siklus); gunakan idempotency key dan jangan mengulang tahap sukses tanpa alasan tercatat. |
| Agent dan provider AI | OpenAI API memerlukan kredensial, jaringan, skema output terstruktur, dan pencatatan token; model/provider yang tersedia dapat berubah. | Isolasi pemanggilan provider di adapter, simpan konfigurasi model di environment/settings, jangan menaruh API key di source code, validasi semua output, dan gunakan stub provider hanya untuk test deterministik—bukan sebagai hasil produksi. |
| Structured output | Format respons model dapat tidak valid atau berubah, sementara setiap tahap memerlukan output yang dapat dipakai tahap berikutnya. | Definisikan schema Pydantic per jenis artifact, validasi di batas agent, log kegagalan validasi, dan jangan menyimpan output tidak valid sebagai hasil sukses. |
| pgvector dan persistent memory | PRD meminta pgvector/memori yang dapat dibaca agent, tetapi belum menentukan provider embedding, model, dimensi vektor, atau kapan semantic retrieval diperlukan. | Siapkan dukungan extension dan desain migrasi yang tidak mengunci dimensi sebelum keputusan embedding dibuat. Gunakan relasi/metadata dan pencarian biasa terlebih dahulu; tetapkan embedding dan retrieval sebagai keputusan implementasi sebelum fitur semantik. |
| Versi data kanonis dan persetujuan | Character/World/Studio Bible perlu versi dan status Draft/Approved, tetapi model perubahan, rollback, dan cakupan persetujuan belum dirinci. | Simpan versi immutable atau riwayat versi eksplisit; agent hanya menerima versi Approved yang terpilih. Persetujuan pengguna adalah perubahan status yang tercatat, bukan perubahan kanon otomatis oleh AI. |
| Estimasi biaya | Harga model dapat berubah dan PRD tidak menentukan sumber tarif, mata uang, atau mekanisme batas anggaran. | Catat provider/model, token input-output, dan tarif yang digunakan saat eksekusi sebagai snapshot. Tetapkan sumber tarif dan mata uang sebelum laporan biaya; batas biaya harus diperiksa sebelum memulai tahap AI berikutnya. |
| Upload dan filesystem | File dapat hilang atau tidak aman bila path, ukuran, MIME type, atau nama file dipercaya begitu saja. | Validasi ekstensi/MIME/ukuran, buat nama penyimpanan internal, batasi lokasi file ke direktori data yang dikonfigurasi, simpan metadata dan status hak penggunaan, serta dokumentasikan backup file bersama backup database. |
| Frontend dan API | Bentuk respons/error API yang tidak konsisten membuat tampilan status dan penanganan kegagalan rapuh. | Tetapkan kontrak REST `/api/v1` dan format error lebih dahulu; gunakan OpenAPI sebagai kontrak integrasi; verifikasi CORS dan URL service antar-container versus URL browser. |
| Dependensi frontend/backend | Pilihan versi React/Vite/Tailwind, versi Python, driver database async/sync, serta versi library dapat tidak cocok bila dipilih terpisah. | Saat fase implementasi, verifikasi kompatibilitas dokumentasi dan lockfile untuk setiap stack sebagai satu kesatuan. Pilih satu pendekatan akses database (sync atau async) dan gunakan konsisten, tanpa menambahkan framework yang tidak diperlukan. |
| Single-user lokal dan keamanan | Belum ada autentikasi pengguna untuk UI, namun endpoint internal n8n tetap harus terlindungi. Service lokal berisiko terekspos bila port dibuka ke jaringan publik. | Pertahankan single-user lokal sesuai MVP; gunakan secret terpisah untuk API internal, simpan di environment lokal, batasi binding/akses service ke kebutuhan lokal, dan jangan mengekspos database. |

## 3. Struktur repository yang diusulkan

Struktur berikut adalah rancangan untuk ditinjau, **belum dibuat pada tahap ini**.

```text
Nara/
├── prd.md
├── IMPLEMENTATION_PLAN.md
├── README.md
├── .env.example
├── .gitignore
├── compose.yaml
├── docker/
│   └── postgres/
│       └── init/                  # Inisialisasi extension/role bila diperlukan
├── apps/
│   ├── api/
│   │   ├── pyproject.toml
│   │   ├── alembic.ini
│   │   ├── alembic/
│   │   ├── app/
│   │   │   ├── api/v1/
│   │   │   ├── core/               # Settings, logging, error handling
│   │   │   ├── db/                 # Engine, session, metadata
│   │   │   ├── models/
│   │   │   ├── schemas/
│   │   │   ├── repositories/
│   │   │   ├── services/
│   │   │   ├── agents/
│   │   │   │   ├── base.py
│   │   │   │   ├── registry.py
│   │   │   │   ├── providers/
│   │   │   │   └── prompts/
│   │   │   ├── storage/
│   │   │   └── main.py
│   │   └── tests/
│   │       ├── unit/
│   │       └── integration/
│   └── web/
│       ├── package.json
│       ├── vite.config.ts
│       ├── src/
│       │   ├── app/
│       │   ├── components/
│       │   ├── features/
│       │   ├── lib/                # API client dan utilitas
│       │   └── styles/
│       └── tests/
├── workflows/
│   ├── NKS_MASTER_PRODUCTION.json
│   ├── NKS_ERROR_HANDLER.json
│   ├── NKS_AGENT_EXECUTION.json
│   └── NKS_QC_REVISION.json
├── data/
│   ├── assets/                     # Data runtime; tidak dimasukkan ke source control
│   └── n8n/                        # Data runtime; tidak dimasukkan ke source control
└── docs/
    ├── architecture.md
    └── operations.md
```

### Batas modul utama

- **API routes:** validasi request/response dan delegasi ke service; tidak memuat logika produksi panjang.
- **Services/repositories:** aturan bisnis dan akses persistence yang terpisah.
- **Agent runtime:** kontrak input-output, registry, prompt, provider adapter, dan log eksekusi.
- **Workflow n8n:** routing/urutan dan callback melalui API internal; tidak menjadi sumber data domain.
- **Frontend features:** halaman dan perilaku per domain; komunikasi backend melalui API client terpusat.
- **Data runtime:** aset, volume n8n, dan kredensial lokal tidak masuk repository.

## 4. Urutan implementasi yang paling efisien

Tahapan berikut menjaga integrasi bisa diverifikasi sejak awal, sambil mempertahankan roadmap dan prioritas foundation dari PRD. Tidak satu pun tahap coding dimulai sebelum rencana ini disetujui.

### Tahap 0 — Persiapan keputusan dan kontrak

1. Konfirmasi rencana, batas MVP, dan keputusan terbuka dalam bagian risiko.
2. Tetapkan versi runtime dan dependency yang saling kompatibel; buat lockfile.
3. Tetapkan format error API, konfigurasi environment, strategi sync/async database, direktori data, dan mekanisme secret internal.
4. Tetapkan definisi status task/episode, idempotency, serta siapa yang berwenang mengubah setiap status.

**Kriteria keluar:** keputusan yang mengubah skema atau kontrak antarservice tidak lagi ambigu.

### Tahap 1 — Foundation lokal dan backend minimum

**Status: Selesai / Runtime Verified** — runtime verification dilaporkan berhasil melalui GitHub Actions oleh pemilik proyek.

1. Inisialisasi repository mengikuti struktur yang disetujui, dokumentasi setup, `.gitignore`, dan `.env.example` tanpa secret.
2. Buat Compose untuk frontend, FastAPI, PostgreSQL+pgvector, dan n8n; siapkan volume persisten, health check, jaringan internal, port lokal, dan database/role terpisah.
3. Implementasikan konfigurasi backend, logging, error handling dasar, koneksi database, Alembic, dan migration awal termasuk extension pgvector.
4. Implementasikan `/health` yang memeriksa kesiapan aplikasi dan dependency yang relevan.
5. Verifikasi startup, dokumentasi Swagger, koneksi database, persistensi setelah restart, dan bahwa secret tidak tercatat di source control.

**Kriteria keluar:** seluruh service inti dapat dijalankan lokal; API dan database sehat; migration dapat diterapkan dari database kosong dan data bertahan setelah restart. Review/laporan fase menjadi checkpoint sebelum tahap lanjutan.

### Tahap 2 — Model domain dan API inti

**Status: Selesai untuk scope yang disetujui.** Migration/seed runtime diverifikasi pemilik melalui GitHub Actions; endpoint inti dan stub diuji dengan FastAPI TestClient.

1. Rancang model relasi serta migration untuk projects, agents, characters, worlds, episodes, tasks, agent_runs, artifacts, assets, memories, qc_reports, workflow_events, dan cost_logs.
2. Implementasikan schema Pydantic dan API proyek, agent read/config, karakter, dunia, episode, task, artifact, dan health.
3. Terapkan status/validasi, timestamp timezone-aware, UUID, JSONB hanya untuk konfigurasi yang memang fleksibel, index, serta aturan penghapusan selektif.
4. Seed data awal proyek dan tujuh definisi agent secara idempoten; jangan mengarang detail kanonis karakter yang belum disetujui.
5. Tambahkan pengujian unit dan integrasi database untuk CRUD, constraint, versi, dan migrasi.

**Kriteria keluar:** CRUD dasar dapat diuji lewat API; data relasional dan status kanonis tersimpan dengan benar.

### Tahap 3 — Agent runtime, output, dan biaya

1. Buat BaseAgent, AgentRegistry, schema output, versioning prompt, dan konfigurasi model/provider. **Bagian 1 selesai:** runtime dasar, registry, schema, dan prompt loader tersedia.
2. Buat OpenAI adapter dengan validasi output, timeout, logging, token, dan penanganan error eksplisit; rahasiakan API key. **Bagian 1 selesai:** adapter OpenAI dan provider mock telah dibuat; pemanggilan API nyata belum dijalankan.
3. Implementasikan tujuh agent bertahap dengan tanggung jawab sesuai PRD; mulai dari Director, Creative Director, dan Scriptwriter sebagai rantai minimum yang bernilai.
4. Implementasikan pencatatan agent run, prompt/model version, artifact, penggunaan token, snapshot tarif, dan status eksekusi.
5. Implementasikan task persisten dan endpoint internal yang terautentikasi/idempoten untuk memulai, menyelesaikan, dan menggagalkan task.
6. Tambahkan unit test agent dengan provider stub dan test kontrak; uji provider nyata hanya bila kredensial disediakan. **Bagian 1 selesai:** unit test registry, mock provider, prompt loader, dan adapter terisolasi tersedia.

**Kriteria keluar:** output terstruktur tervalidasi, dapat ditelusuri, dan kegagalan tidak ditandai sebagai sukses.

### Tahap 4 — Workflow produksi dan QC

1. Tetapkan kontrak callback FastAPI–n8n dan aturan transisi status.
2. Ekspor workflow `NKS_MASTER_PRODUCTION`, `NKS_ERROR_HANDLER`, `NKS_AGENT_EXECUTION`, dan `NKS_QC_REVISION` sebagai JSON yang dapat diimpor.
3. Hubungkan produksi episode ke webhook n8n; pastikan API mengembalikan respons tanpa menunggu generasi AI.
4. Implementasikan urutan agent, simpan artifact tiap tahap, lanjutkan hanya saat sukses, retry teknis terbatas, penghentian manual, serta audit workflow event.
5. Implementasikan QC dengan kriteria/bobot PRD, kegagalan kritis, rekomendasi revisi, maksimal tiga siklus revisi, dan jalur Needs Human Review.
6. Uji jalur sukses, kegagalan, timeout/retry, idempotensi, revisi QC, dan tidak mengulang tahap sukses.

**Kriteria keluar:** simulasi produksi ujung-ke-ujung tercatat dan dapat dipulihkan tanpa duplikasi task atau artifact.

### Tahap 5 — File asset, knowledge, dan kontrol biaya

1. Implementasikan upload lokal dengan validasi file, kategori, metadata, hubungan ke karakter/episode, dan status hak penggunaan.
2. Implementasikan versi Brand/Character/World/Story Bible, sumber perubahan, persetujuan pengguna, serta pembacaan hanya versi Approved oleh agent.
3. Implementasikan penggunaan memori terpilih oleh agent; tambahkan embedding/vector retrieval setelah model/dimensi embedding disetujui.
4. Implementasikan laporan biaya berdasarkan episode dan agent, konfigurasi batas, serta blokir atau permintaan persetujuan sebelum biaya tambahan ketika batas tercapai.
5. Dokumentasikan backup dan pemulihan database serta direktori aset.

**Kriteria keluar:** file dan pengetahuan bertahan, versi kanonis dapat ditinjau, dan penggunaan AI dapat diaudit terhadap anggaran.

### Tahap 6 — Frontend dan integrasi UI

1. Bootstrap React/Vite/TypeScript/Tailwind dan API client berdasarkan OpenAPI.
2. Buat layout studio, navigasi, status, loading/error/empty states, dan dashboard.
3. Implementasikan fitur Projects, Agent Center, Characters, Worlds, Episodes, Production Manager, Artifact Viewer, Studio Knowledge, Asset Library, Analytics & Finance, dan Settings sesuai lingkup MVP.
4. Integrasikan pembuatan episode, pemantauan asinkron, peninjauan artifact, persetujuan, dan permintaan revisi.
5. Pastikan UI tidak menampilkan tombol produksi yang hanya placeholder; tandai kapabilitas yang belum tersedia secara eksplisit.
6. Jalankan test komponen/alur UI dan pemeriksaan responsif desktop.

**Kriteria keluar:** alur produksi dan peninjauan dapat digunakan dari dashboard tanpa bergantung pada manipulasi database langsung.

### Tahap 7 — Stabilization dan penerimaan MVP

1. Jalankan suite unit, API integration, migration, workflow, upload, biaya, dan UI.
2. Lakukan simulasi produksi lengkap; verifikasi tujuh agent dapat dipanggil, output tersimpan, QC berjalan, dashboard mencerminkan status, serta token/biaya tercatat.
3. Uji kegagalan dependency, retry, penghentian manual, restart container, backup/pemulihan, autentikasi endpoint internal, dan larangan publikasi otomatis.
4. Perbaiki hanya temuan yang terkait acceptance criteria; catat keterbatasan provider eksternal.
5. Dokumentasikan setup, konfigurasi, backup, troubleshooting, hasil test, dan instruksi menjalankan aplikasi.

**Kriteria keluar:** acceptance criteria AC-001–AC-015 yang berlaku untuk MVP terbukti melalui test atau verifikasi terdokumentasi.

## 5. Risiko teknis dan mitigasi

| Risiko | Dampak | Mitigasi / kontrol verifikasi |
|---|---|---|
| Orkestrasi n8n dan backend memiliki dua sumber status | Episode menggantung, task duplikat, atau sulit dipulihkan | Status domain dimiliki backend; semua transisi melalui endpoint tervalidasi; n8n menyimpan orkestrasi, bukan domain truth. Uji idempotensi dan pemulihan. |
| Pemanggilan model lambat, gagal, atau menghasilkan output salah format | Workflow macet atau artifact tidak dapat digunakan | Eksekusi asinkron, timeout/retry terukur, schema validation, failure state eksplisit, dan log run yang dapat ditelusuri. |
| Retry menaikkan biaya atau mengulang hasil valid | Pemborosan biaya dan inkonsistensi versi artifact | Bedakan retry teknis/revisi kreatif, simpan hasil tahap sukses, gunakan ID unik/idempotency, batasi retry dan siklus QC. |
| Aturan canon berubah tanpa persetujuan | Konsistensi karakter/dunia rusak | Versi dan audit trail; agent membaca versi Approved; perubahan canon memerlukan persetujuan pengguna dan tidak menimpa versi sebelumnya. |
| Tarif/model provider berubah | Laporan biaya tidak akurat | Catat model, token, tarif snapshot dan waktu; siapkan kebijakan update tarif serta cek budget sebelum pekerjaan baru. |
| Kehilangan atau penyalahgunaan aset lokal | Kehilangan data, file di luar direktori, atau unggahan tak aman | Validasi upload, path terkontrol, hak akses minimum, backup terpisah, dan uji pemulihan aset plus metadata. |
| Schema awal terlalu kaku atau migration sulit diubah | Hambatan evolusi produk dan risiko kehilangan data | Migration kecil dan berurutan, constraint/index terencana, data sensitif tidak ditimpa; uji migration dari kondisi kosong dan upgrade. |
| Volume scope UI/backend terlalu besar untuk satu iterasi | Banyak modul tampak ada tetapi tidak berfungsi | Kirim per vertical slice: backend/data → workflow → UI alur yang sama; tiap tahap memiliki kriteria keluar dan test sebelum lanjut. |
| Vector memory dibangun sebelum embedding ditentukan | Rework schema dan biaya implementasi tanpa nilai | Aktifkan extension dan jaga model agar siap; tunda dimensi/index/retrieval sampai provider serta tujuan pencarian diputuskan. |
| Layanan lokal tidak aman atau secret bocor | Akses internal/biaya provider tanpa izin | Environment lokal di-ignore, `.env.example` tanpa nilai rahasia, API key tidak di-log, internal API memakai secret, dan database tidak dipublikasikan. |

## 6. Keputusan yang perlu dikonfirmasi sebelum coding

Rencana ini menggunakan asumsi konservatif berikut; mohon tinjau bersama rencana:

1. **Embedding untuk pgvector:** belum ditetapkan. Fase awal menyiapkan extension dan model data tanpa memaksa provider/dimensi embedding. Semantic retrieval aktif setelah pilihan model disetujui.
2. **Tarif AI:** sumber tarif dan mata uang belum ditetapkan. Sistem akan menyimpan snapshot tarif per run; sumber tarif final perlu dipilih sebelum laporan biaya dipakai sebagai kontrol finansial.
3. **Detail Character Bible:** nama Nara, Piko, Momo, dan Lumi boleh menjadi data awal/status Draft, tetapi atribut visual/personality tidak akan diisi sebagai fakta tanpa referensi yang disetujui.
4. **Database n8n:** direncanakan memakai PostgreSQL lokal yang sama bila kompatibel, dengan database/role dan kredensial terpisah dari aplikasi.
5. **Pilihan library pendukung frontend dan versi dependency:** ditentukan saat Tahap 0 berdasarkan kompatibilitas; hanya dependency yang dibutuhkan untuk requirement yang ditambahkan.

## 7. Checkpoint persetujuan dan laporan

- **Tahap 0:** keputusan disepakati dan dicatat di `docs/decisions.md`.
- **Tahap 1:** **Selesai / Runtime Verified**, berdasarkan konfirmasi pemilik bahwa runtime verification GitHub Actions berhasil.
- **Tahap 2:** model, migration, seed, schema Pydantic, dan endpoint API inti telah diimplementasikan; laporan checkpoint disampaikan sebelum memulai Tahap 3.
- **Tahap 3 Bagian 1:** infrastruktur agen, adapter OpenAI/mock, prompt loader, dan unit test telah diimplementasikan; tujuh agen dan endpoint runtime belum dimulai.
- **Setiap fase:** tampilkan perubahan, hasil test/verifikasi, keterbatasan, dan instruksi menjalankan yang relevan.
- **Perubahan scope/keputusan teknologi:** minta persetujuan sebelum mengubah requirement atau menambah fitur di luar MVP.

## 8. Pemetaan requirement ke fase

- Foundation, Compose, FastAPI, database, migration, logging: **Tahap 1**.
- Project/agent/character/world/episode, task, artifact API: **Tahap 2**.
- Agent runtime, structured output, prompt, token dan biaya: **Tahap 3**.
- n8n, urutan produksi, retry, QC dan revisi: **Tahap 4**.
- Aset, studio knowledge, versioning, budget: **Tahap 5**.
- Dashboard dan halaman modul: **Tahap 6**.
- Integrasi, reliabilitas, backup, dan acceptance criteria: **Tahap 7**.
