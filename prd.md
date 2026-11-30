# PRODUCT REQUIREMENTS DOCUMENT (PRD)
# NARA & KAWAN SEMESTA — AI ANIMATION STUDIO

**Versi:** 1.0  
**Status:** Final — Initial Development Specification  
**Product Type:** Local Web-Based AI Animation Studio  
**Development Priority:** Foundation / MVP  
**Architecture:** Hybrid Multi-Agent AI System

---

# 1. PRODUCT OVERVIEW

## 1.1 Nama Produk

Nara & Kawan Semesta — AI Animation Studio.

## 1.2 Deskripsi Produk

Nara & Kawan Semesta merupakan platform AI Animation Studio berbasis web yang dirancang untuk membantu proses perencanaan, pengembangan cerita, pembuatan karakter, penyusunan storyboard, generasi aset visual, dan evaluasi kualitas animasi secara terintegrasi melalui sistem multi-agent AI.

Platform ini berfungsi sebagai pusat kendali produksi animasi. Pengguna dapat mengelola proyek, karakter, dunia cerita, episode, AI agents, aset produksi, dan workflow melalui satu dashboard.

Sistem menggunakan pendekatan Hybrid Multi-Agent Architecture, yaitu satu agen utama bernama Studio Director yang mengoordinasikan sejumlah agen spesialis dengan tugas dan tanggung jawab masing-masing.

Pada tahap awal, sistem dikembangkan menggunakan tujuh AI agents. Arsitektur harus memungkinkan penambahan agen baru tanpa perlu membangun ulang keseluruhan sistem.

## 1.3 Visi Produk

Membangun studio animasi berbasis AI yang mampu mengotomatisasi proses produksi konten animasi dari ide hingga hasil produksi akhir, dengan tetap menjaga konsistensi karakter, kualitas cerita, identitas visual, dan efisiensi biaya.

## 1.4 Tujuan Produk

1. Mengintegrasikan proses produksi animasi dalam satu platform.
2. Mengotomatisasi pekerjaan kreatif menggunakan AI agents.
3. Menjaga konsistensi karakter dan dunia cerita.
4. Mengelola aset dan pengetahuan produksi secara terpusat.
5. Mengurangi pekerjaan manual dalam proses produksi.
6. Menyediakan workflow produksi yang dapat dipantau dan dievaluasi.
7. Membangun fondasi sistem yang dapat dikembangkan menjadi studio animasi otomatis dengan 15 AI agents.

---

# 2. PRODUCT IDENTITY

## 2.1 Identitas Channel

- Nama: Nara & Kawan Semesta.
- Bahasa utama: Bahasa Indonesia.
- Target audiens: Semua kelompok usia.
- Format konten: YouTube Shorts dan video long-form.
- Jenis konten: Mixed content.
- Gaya visual: Realistic 3D.
- Konsep dunia: Mixed world concept.
- Fokus karakter: Human-centered characters.

## 2.2 Identitas Kreatif

Platform harus menyediakan sistem pengelolaan identitas kreatif yang mencakup:

1. Brand Bible.
2. Character Bible.
3. World Bible.
4. Story Bible.
5. Visual Style Guide.
6. Production Bible.

Seluruh informasi tersebut menjadi referensi utama AI agents ketika mengerjakan proyek.

Perubahan terhadap identitas karakter, dunia, dan aturan cerita harus memiliki mekanisme versi serta persetujuan pengguna.

---

# 3. TARGET USERS

## 3.1 Primary User

Pemilik dan pengelola Nara & Kawan Semesta yang bertindak sebagai Studio Owner.

## 3.2 User Responsibilities

Pengguna memiliki kewenangan untuk:

- Membuat dan mengelola proyek.
- Mengembangkan identitas channel.
- Mengelola karakter dan dunia cerita.
- Membuat permintaan produksi episode.
- Mengatur AI agents.
- Memantau workflow produksi.
- Meninjau dan menyetujui hasil AI.
- Mengelola aset produksi.
- Mengontrol anggaran penggunaan AI.
- Mengakses laporan produksi.

## 3.3 User Model

MVP menggunakan sistem single-user lokal.

Arsitektur harus memungkinkan pengembangan menjadi multi-user pada tahap berikutnya.

---

# 4. PRODUCT SCOPE

## 4.1 MVP Scope

Pengembangan pertama difokuskan pada foundation system.

Fitur yang wajib tersedia:

1. Web Dashboard.
2. Project Management.
3. AI Agent Management.
4. Agent Runtime.
5. Character Management.
6. World Management.
7. Episode Management.
8. Production Workflow.
9. Artifact Management.
10. Asset Management dasar.
11. Quality Control.
12. Production Logs.
13. Cost Monitoring dasar.
14. Database dan persistent memory.

## 4.2 Out of Scope for MVP

Fitur berikut tidak wajib tersedia pada versi pertama:

- Generasi video otomatis end-to-end.
- Animasi 3D otomatis melalui Blender.
- Text-to-speech otomatis.
- Voice cloning.
- Publikasi otomatis ke YouTube.
- Analitik performa YouTube.
- Multi-user collaboration.
- Mobile application.
- Sistem pembayaran.
- Marketplace aset.
- Advanced analytics.
- Seluruh 15 AI agents.

Fitur tersebut harus dipertimbangkan dalam arsitektur, tetapi tidak boleh menghambat penyelesaian MVP.

---

# 5. TECHNICAL REQUIREMENTS

## 5.1 Architecture

Gunakan Hybrid Multi-Agent Architecture.

Komponen utama:

1. Frontend Application.
2. Backend API.
3. Agent Runtime.
4. Workflow Orchestration.
5. Relational Database.
6. Persistent Memory.
7. Asset Storage.
8. AI Provider Integration.

## 5.2 Technology Stack

| Component | Technology |
|---|---|
| Frontend | React + Vite |
| Language | TypeScript |
| UI Styling | Tailwind CSS |
| Backend | Python + FastAPI |
| Database | PostgreSQL |
| Vector Database | pgvector |
| ORM | SQLAlchemy |
| Migration | Alembic |
| Workflow | n8n |
| AI Integration | OpenAI API Adapter |
| Validation | Pydantic |
| Containerization | Docker Compose |
| Asset Storage | Local Filesystem |
| API Documentation | OpenAPI / Swagger |

Gunakan versi dependency yang stabil dan saling kompatibel. Hindari penggunaan dependency yang tidak diperlukan.

## 5.3 Deployment

Deployment dilakukan secara lokal menggunakan Docker Compose.

Alamat layanan pengembangan:

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Swagger: http://localhost:8000/docs
- n8n: http://localhost:5678
- PostgreSQL: localhost:5432

Semua service inti harus dapat dijalankan melalui satu perintah Docker Compose.

Pemanggilan AI melalui API dapat membutuhkan koneksi internet.

## 5.4 Architecture Principles

1. Modular architecture.
2. Separation of concerns.
3. API-first development.
4. Database as the source of truth.
5. Reusable agent architecture.
6. Structured AI outputs.
7. Versioned prompts and artifacts.
8. Configurable AI providers.
9. Local-first deployment.
10. Cost-efficient execution.

---

# 6. SYSTEM MODULES AND FUNCTIONAL REQUIREMENTS

## MODULE 01 — STUDIO DASHBOARD

### Description

Dashboard menjadi halaman utama yang menampilkan kondisi keseluruhan studio.

### Functional Requirements

FR-001: Sistem harus menampilkan nama Nara & Kawan Semesta.

FR-002: Sistem harus menampilkan jumlah proyek aktif.

FR-003: Sistem harus menampilkan jumlah episode yang sedang diproduksi.

FR-004: Sistem harus menampilkan jumlah AI agents yang aktif.

FR-005: Sistem harus menampilkan ringkasan status produksi.

FR-006: Sistem harus menampilkan aktivitas produksi terbaru.

FR-007: Sistem harus menampilkan penggunaan biaya AI.

FR-008: Sistem harus menyediakan navigasi menuju seluruh modul utama.

### Dashboard Components

- Total Projects.
- Active Episodes.
- Active AI Agents.
- Pending Tasks.
- Completed Productions.
- Recent Activities.
- AI Usage and Cost.
- Production Status Overview.

---

## MODULE 02 — PROJECT MANAGEMENT

### Description

Modul untuk mengelola proyek animasi.

### Functional Requirements

FR-009: Pengguna dapat membuat proyek baru.

FR-010: Pengguna dapat melihat seluruh proyek.

FR-011: Pengguna dapat mengubah informasi proyek.

FR-012: Pengguna dapat mengarsipkan proyek.

FR-013: Setiap proyek memiliki konfigurasi kreatif sendiri.

FR-014: Setiap proyek dapat memiliki karakter, dunia, episode, dan aset.

### Project Attributes

- Project ID.
- Project Name.
- Description.
- Language.
- Visual Style.
- Target Audience.
- Content Format.
- Content Type.
- World Concept.
- Project Status.
- Creation Date.

### Initial Project

Nama proyek: Nara & Kawan Semesta.

Bahasa: Indonesia.

Target audiens: All Ages.

Visual style: Realistic 3D.

Content format: Shorts and Long-form.

Content type: Mixed.

---

## MODULE 03 — AI AGENT CENTER

### Description

Modul untuk mengelola dan memantau seluruh AI agents.

### Functional Requirements

FR-015: Sistem harus menampilkan daftar AI agents.

FR-016: Setiap agen memiliki nama, deskripsi, peran, dan status.

FR-017: Pengguna dapat melihat konfigurasi agen.

FR-018: Pengguna dapat mengaktifkan dan menonaktifkan agen.

FR-019: Sistem harus menyimpan konfigurasi prompt setiap agen.

FR-020: Sistem harus mencatat riwayat eksekusi agen.

FR-021: Sistem harus menampilkan status eksekusi agen.

FR-022: Sistem harus mencatat penggunaan token dan estimasi biaya.

FR-023: Sistem harus memungkinkan pergantian model AI melalui konfigurasi.

### Seven Initial Agents

**Agent 01 — Studio Director**

Responsibilities:
- Menerima permintaan produksi.
- Memahami tujuan episode.
- Membagi pekerjaan menjadi beberapa task.
- Menentukan urutan eksekusi agen.
- Mengelola workflow.
- Memastikan seluruh tahap produksi selesai.

**Agent 02 — Creative Director**

Responsibilities:
- Menentukan konsep kreatif episode.
- Menentukan tema dan pesan cerita.
- Menentukan tone dan mood.
- Menentukan arah visual.
- Menjaga konsistensi dengan identitas channel.

**Agent 03 — Scriptwriter**

Responsibilities:
- Mengembangkan ide cerita.
- Menulis sinopsis.
- Membuat logline.
- Menulis naskah.
- Membuat dialog.
- Menentukan konflik dan penyelesaian.
- Mengestimasi durasi cerita.

**Agent 04 — Character Designer**

Responsibilities:
- Mengembangkan spesifikasi karakter.
- Menentukan penampilan fisik.
- Menentukan pakaian.
- Menentukan warna karakter.
- Menentukan ekspresi.
- Menjaga konsistensi karakter berdasarkan Character Bible.

**Agent 05 — Storyboard Agent**

Responsibilities:
- Mengubah naskah menjadi storyboard.
- Membagi cerita menjadi scene.
- Membagi scene menjadi shot.
- Menentukan camera angle.
- Menentukan framing.
- Menentukan camera movement.
- Menentukan visual description.

**Agent 06 — Image & Video Generation Agent**

Responsibilities:
- Menghasilkan prompt gambar.
- Menghasilkan prompt video.
- Menentukan visual references.
- Menyusun negative prompts jika didukung.
- Mengelola permintaan generasi media.
- Mencatat metadata hasil generasi.
- Mendukung unggah aset manual apabila provider belum tersedia.

**Agent 07 — Quality Control Agent**

Responsibilities:
- Mengevaluasi hasil naskah.
- Memeriksa konsistensi karakter.
- Memeriksa kontinuitas cerita.
- Memeriksa kualitas visual jika aset tersedia.
- Memeriksa kesesuaian hasil dengan brief.
- Memberikan skor.
- Memberikan rekomendasi revisi.
- Menentukan status kelulusan.

---

## MODULE 04 — CHARACTER MANAGEMENT

### Description

Modul untuk mengelola seluruh karakter dalam semesta Nara & Kawan Semesta.

### Functional Requirements

FR-024: Pengguna dapat membuat karakter baru.

FR-025: Pengguna dapat melihat daftar karakter.

FR-026: Pengguna dapat mengubah spesifikasi karakter.

FR-027: Pengguna dapat mengunggah referensi visual karakter.

FR-028: Sistem harus menyimpan deskripsi karakter.

FR-029: Sistem harus menyimpan personality profile.

FR-030: Sistem harus menyimpan visual specification.

FR-031: Sistem harus menyediakan status Draft, Approved, dan Archived.

FR-032: Sistem harus menyimpan versi karakter.

FR-033: AI agents harus dapat membaca karakter yang sudah disetujui.

### Character Attributes

- Character ID.
- Character Name.
- Character Code.
- Age Description.
- Physical Appearance.
- Personality.
- Background.
- Clothing.
- Main Colors.
- Facial Features.
- Body Proportions.
- Voice Characteristics.
- Visual Reference.
- Character Version.
- Canon Status.

### Initial Character Set

Karakter awal yang disiapkan untuk pengembangan:

- Nara.
- Piko.
- Momo.
- Lumi.

Detail final karakter harus mengikuti Character Bible yang disetujui pengguna. AI tidak boleh mengubah identitas karakter secara sepihak.

---

## MODULE 05 — WORLD MANAGEMENT

### Description

Modul untuk mengelola dunia dan lingkungan cerita.

### Functional Requirements

FR-034: Pengguna dapat membuat dunia cerita.

FR-035: Pengguna dapat mengelola deskripsi dunia.

FR-036: Pengguna dapat menentukan aturan dunia.

FR-037: Pengguna dapat mengelola lokasi dan lingkungan.

FR-038: Pengguna dapat menyimpan referensi visual lingkungan.

FR-039: Sistem harus menyimpan versi World Bible.

FR-040: AI agents harus menggunakan aturan dunia yang sudah disetujui.

### World Attributes

- World ID.
- World Name.
- Description.
- World Concept.
- Geography.
- Locations.
- Environment.
- World Rules.
- Visual Style.
- Reference Assets.
- Version.
- Approval Status.

---

## MODULE 06 — EPISODE MANAGEMENT

### Description

Modul untuk mengelola produksi setiap episode.

### Functional Requirements

FR-041: Pengguna dapat membuat episode.

FR-042: Pengguna dapat menentukan judul episode.

FR-043: Pengguna dapat menulis episode brief.

FR-044: Pengguna dapat menentukan format Shorts atau Long-form.

FR-045: Pengguna dapat menentukan target durasi.

FR-046: Pengguna dapat memulai workflow produksi.

FR-047: Pengguna dapat memantau status produksi.

FR-048: Pengguna dapat melihat hasil dari setiap agen.

FR-049: Pengguna dapat menyetujui atau meminta revisi artifact.

FR-050: Sistem harus menyimpan riwayat produksi episode.

### Episode Status

- Draft.
- Queued.
- In Production.
- Waiting for Review.
- Needs Revision.
- QC Passed.
- Completed.
- Failed.
- Archived.

### Episode Attributes

- Episode ID.
- Project ID.
- Episode Number.
- Title.
- Synopsis.
- Production Brief.
- Content Format.
- Target Duration.
- Production Status.
- Creation Date.
- Completion Date.

---

## MODULE 07 — PRODUCTION WORKFLOW

### Description

Modul yang mengintegrasikan seluruh AI agents melalui n8n.

### Functional Requirements

FR-051: Sistem harus dapat memulai workflow dari permintaan pengguna.

FR-052: Studio Director harus mengatur urutan agen.

FR-053: Setiap agen harus menerima input terstruktur.

FR-054: Output agen harus disimpan sebagai artifact.

FR-055: Sistem harus melanjutkan ke agen berikutnya setelah tahap sebelumnya berhasil.

FR-056: Sistem harus menghentikan workflow ketika terjadi kegagalan kritis.

FR-057: Sistem harus mendukung retry.

FR-058: Sistem harus mendukung revisi berdasarkan hasil QC.

FR-059: Sistem harus mencatat setiap workflow event.

FR-060: Sistem harus mendukung penghentian workflow secara manual.

### Main Production Sequence

1. User creates episode.
2. Studio Director receives production request.
3. Creative Director defines creative direction.
4. Scriptwriter creates episode script.
5. Character Designer creates or validates character requirements.
6. Storyboard Agent creates scene and shot breakdown.
7. Image & Video Generation Agent creates prompts or media assets.
8. Quality Control Agent evaluates production artifacts.
9. If failed, the responsible agent receives a revision request.
10. If passed, the episode is marked QC Passed.
11. User reviews and approves the production output.

### Workflow Rules

- Maksimal tiga siklus revisi QC.
- Retry teknis dibedakan dari revisi kreatif.
- Task yang berhasil tidak boleh dijalankan ulang tanpa alasan.
- Semua output harus tercatat.
- Setiap task harus memiliki ID unik.
- Kegagalan berulang harus masuk ke status Needs Human Review.
- Workflow tidak boleh memublikasikan konten otomatis pada MVP.

---

## MODULE 08 — ARTIFACT MANAGEMENT

### Description

Modul untuk menyimpan hasil pekerjaan AI agents.

### Functional Requirements

FR-061: Sistem harus menyimpan output setiap agen.

FR-062: Setiap artifact memiliki jenis dan versi.

FR-063: Pengguna dapat melihat isi artifact.

FR-064: Pengguna dapat mengunduh artifact dalam format yang sesuai.

FR-065: Sistem harus menyimpan status persetujuan.

FR-066: Sistem harus menghubungkan artifact dengan episode dan agen pembuatnya.

### Artifact Types

- Production Brief.
- Creative Direction.
- Story Concept.
- Episode Script.
- Character Design.
- Storyboard.
- Image Prompt.
- Video Prompt.
- QC Report.

---

## MODULE 09 — ASSET LIBRARY

### Description

Modul penyimpanan aset produksi.

### Functional Requirements

FR-067: Pengguna dapat mengunggah aset.

FR-068: Pengguna dapat melihat daftar aset.

FR-069: Pengguna dapat mengategorikan aset.

FR-070: Sistem harus menyimpan metadata aset.

FR-071: Sistem harus menghubungkan aset dengan karakter atau episode.

FR-072: Sistem harus mencatat status hak penggunaan aset.

### Asset Categories

- Character Images.
- Environment Images.
- Storyboard Images.
- Generated Images.
- Generated Videos.
- Audio.
- Voice References.
- Other Production Assets.

File media disimpan pada local filesystem. Database hanya menyimpan metadata dan lokasi file.

---

## MODULE 10 — QUALITY CONTROL

### Description

Modul evaluasi hasil produksi.

### Functional Requirements

FR-073: QC Agent harus memberikan skor evaluasi.

FR-074: QC Agent harus memberikan daftar masalah.

FR-075: QC Agent harus memberikan rekomendasi perbaikan.

FR-076: Sistem harus menyimpan hasil QC.

FR-077: Sistem harus mendukung proses revisi.

FR-078: Sistem harus membedakan masalah kritis dan nonkritis.

### Initial QC Weighting

| Evaluation Criteria | Weight |
|---|---:|
| Character Consistency | 30% |
| Story Quality | 25% |
| Story Continuity | 20% |
| Visual Quality | 15% |
| Technical Quality | 10% |
| Total | 100% |

Passing Score: 90/100.

Critical failures override the numerical score.

---

## MODULE 11 — STUDIO KNOWLEDGE

### Description

Modul pengelolaan pengetahuan dan persistent memory.

### Functional Requirements

FR-079: Sistem harus menyimpan Brand Bible.

FR-080: Sistem harus menyimpan Character Bible.

FR-081: Sistem harus menyimpan World Bible.

FR-082: Sistem harus menyimpan Story Bible.

FR-083: Sistem harus menyediakan memori yang dapat dibaca AI agents.

FR-084: Sistem harus mendukung versi informasi.

FR-085: Sistem harus membedakan informasi Draft dan Approved.

FR-086: Sistem harus memprioritaskan data kanonis yang sudah disetujui.

FR-087: Sistem harus mencatat sumber dan waktu perubahan informasi.

### Memory Categories

- Brand Memory.
- Character Memory.
- World Memory.
- Story Memory.
- Asset Memory.
- Operational Memory.

---

## MODULE 12 — ANALYTICS AND COST MONITORING

### Description

Modul untuk memantau aktivitas dan efisiensi penggunaan AI.

### Functional Requirements

FR-088: Sistem harus mencatat penggunaan token.

FR-089: Sistem harus mencatat provider dan model.

FR-090: Sistem harus menghitung estimasi biaya.

FR-091: Sistem harus menampilkan biaya berdasarkan episode.

FR-092: Sistem harus menampilkan biaya berdasarkan agen.

FR-093: Sistem harus memiliki batas biaya produksi.

FR-094: Sistem harus menghentikan atau meminta persetujuan apabila anggaran terlampaui.

---

# 7. DATABASE REQUIREMENTS

Gunakan PostgreSQL dengan pgvector.

Tabel utama:

1. projects
2. agents
3. characters
4. worlds
5. episodes
6. tasks
7. agent_runs
8. artifacts
9. assets
10. memories
11. qc_reports
12. workflow_events
13. cost_logs

Ketentuan database:

- Gunakan UUID sebagai primary key.
- Gunakan foreign key untuk relasi.
- Gunakan JSONB untuk konfigurasi fleksibel.
- Gunakan TIMESTAMPTZ untuk timestamp.
- Gunakan migration Alembic.
- Buat index untuk kolom pencarian dan relasi yang sering digunakan.
- Terapkan cascade delete secara selektif.
- Simpan versi karakter, dunia, prompt, dan artifact.
- Jangan menyimpan file media sebagai binary dalam database.

---

# 8. API REQUIREMENTS

Gunakan REST API dengan prefix `/api/v1`.

Endpoint utama:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Health check |
| GET | /api/v1/projects | List projects |
| POST | /api/v1/projects | Create project |
| GET | /api/v1/projects/{id} | Project details |
| GET | /api/v1/agents | List agents |
| GET | /api/v1/agents/{code} | Agent details |
| POST | /api/v1/episodes | Create episode |
| GET | /api/v1/episodes/{id} | Episode details |
| POST | /api/v1/episodes/{id}/produce | Start production |
| GET | /api/v1/tasks/{id} | Task status |
| GET | /api/v1/episodes/{id}/artifacts | List artifacts |
| POST | /api/v1/internal/agent-runs | Execute agent |
| POST | /api/v1/internal/tasks/{id}/complete | Complete task |
| POST | /api/v1/internal/tasks/{id}/fail | Fail task |

API requirements:

- Gunakan Pydantic validation.
- Gunakan consistent JSON response.
- Implementasikan error handling.
- Implementasikan request logging.
- Gunakan internal API authentication untuk komunikasi n8n.
- Dokumentasikan API melalui Swagger.
- Terapkan idempotency pada endpoint yang memicu pekerjaan berulang.

---

# 9. N8N WORKFLOW REQUIREMENTS

Workflow utama bernama:

NKS_MASTER_PRODUCTION.

Node sequence:

1. Webhook Trigger.
2. Get Task.
3. Validate Input.
4. Switch Agent.
5. Execute Agent.
6. Validate Agent Output.
7. Save Artifact.
8. Check Workflow Status.
9. Continue Next Agent.
10. Error Handler.
11. Finalize Production.

Workflow harus terintegrasi dengan FastAPI.

n8n bertanggung jawab atas orkestrasi, sedangkan FastAPI bertanggung jawab atas logika bisnis, pemanggilan AI, validasi, dan persistensi data.

Buat workflow tambahan:

- NKS_ERROR_HANDLER.
- NKS_AGENT_EXECUTION.
- NKS_QC_REVISION.

Workflow harus dapat di-export dan di-import melalui file JSON.

---

# 10. USER INTERFACE REQUIREMENTS

## 10.1 Design Direction

Buat antarmuka modern, minimalis, profesional, dan memiliki karakter visual studio kreatif.

UI tidak boleh terlihat seperti dashboard admin generik.

Gunakan:
- Layout sidebar.
- Top navigation.
- Dashboard cards.
- Data tables.
- Status badges.
- Modal forms.
- Activity timeline.
- Progress indicators.
- Responsive layout.

Prioritaskan desktop experience karena platform digunakan sebagai workstation produksi.

## 10.2 Main Navigation

Sidebar utama:

1. Studio Dashboard.
2. Projects.
3. AI Agent Center.
4. Characters.
5. Worlds.
6. Episodes.
7. Production Manager.
8. Studio Knowledge.
9. Asset Library.
10. Analytics & Finance.
11. Settings.

## 10.3 Page Requirements

### Dashboard

Menampilkan statistik produksi dan aktivitas terbaru.

### Projects

Menampilkan seluruh proyek dengan fungsi create, edit, view, dan archive.

### AI Agent Center

Menampilkan tujuh agen, status, konfigurasi, penggunaan token, dan riwayat eksekusi.

### Characters

Menampilkan kartu karakter, detail karakter, visual reference, dan version history.

### Worlds

Menampilkan dunia cerita, aturan dunia, dan lokasi.

### Episodes

Menampilkan daftar episode, status, brief, dan hasil produksi.

### Production Manager

Menampilkan workflow produksi secara visual, task status, riwayat eksekusi, dan hasil setiap agen.

### Studio Knowledge

Menampilkan Brand Bible, Character Bible, World Bible, Story Bible, dan memori operasional.

### Asset Library

Menampilkan file aset berdasarkan kategori.

### Analytics & Finance

Menampilkan penggunaan token, estimasi biaya, dan aktivitas produksi.

### Settings

Mengelola konfigurasi sistem, AI provider, model, budget, dan storage.

---

# 11. NON-FUNCTIONAL REQUIREMENTS

## Performance

NFR-001: Dashboard harus dapat dimuat secara responsif dalam lingkungan lokal.

NFR-002: API sederhana harus memberikan respons tanpa menunggu eksekusi AI.

NFR-003: Eksekusi AI harus berjalan secara asynchronous melalui task/workflow.

NFR-004: Sistem harus dapat menangani proses yang gagal tanpa kehilangan data yang sudah tersimpan.

## Reliability

NFR-005: Sistem harus memiliki error handling.

NFR-006: Sistem harus mendukung retry dengan batas tertentu.

NFR-007: Sistem harus memiliki logging.

NFR-008: Sistem harus menyimpan hasil pekerjaan secara persisten.

## Security

NFR-009: API key tidak boleh ditulis langsung dalam source code.

NFR-010: Endpoint internal harus memiliki autentikasi.

NFR-011: File upload harus divalidasi.

NFR-012: Database tidak boleh diekspos ke jaringan publik.

NFR-013: Sistem harus menyediakan backup database dan aset.

## Maintainability

NFR-014: Kode harus modular.

NFR-015: Setiap agen harus dapat dikembangkan secara independen.

NFR-016: Prompt harus terpisah dari source code utama.

NFR-017: Konfigurasi harus menggunakan environment variables.

NFR-018: Seluruh perubahan database harus melalui migration.

---

# 12. DEVELOPMENT ROADMAP

## PHASE 1 — FOUNDATION

Priority: Critical.

Tasks:

1. Initialize repository.
2. Create project directory structure.
3. Configure Docker Compose.
4. Configure PostgreSQL.
5. Enable pgvector.
6. Create database migrations.
7. Build FastAPI backend.
8. Build database models.
9. Build Pydantic schemas.
10. Implement API endpoints.
11. Implement basic logging.

Deliverable:

Working local infrastructure and backend.

## PHASE 2 — AGENT SYSTEM

Priority: Critical.

Tasks:

1. Create BaseAgent class.
2. Create AgentRegistry.
3. Create LLM Provider Adapter.
4. Create Prompt Management.
5. Implement Studio Director.
6. Implement Creative Director.
7. Implement Scriptwriter.
8. Implement Character Designer.
9. Implement Storyboard Agent.
10. Implement Image & Video Generation Agent.
11. Implement Quality Control Agent.
12. Implement Agent Execution Logs.

Deliverable:

Seven functional AI agents.

## PHASE 3 — WORKFLOW ORCHESTRATION

Priority: Critical.

Tasks:

1. Install n8n.
2. Configure database.
3. Create webhook.
4. Connect n8n to FastAPI.
5. Create master workflow.
6. Implement agent routing.
7. Implement retry mechanism.
8. Implement artifact storage.
9. Implement QC revision loop.
10. Implement error handling.

Deliverable:

Working multi-agent production workflow.

## PHASE 4 — FRONTEND DASHBOARD

Priority: High.

Tasks:

1. Initialize React + Vite.
2. Configure TypeScript.
3. Configure Tailwind CSS.
4. Create dashboard layout.
5. Create sidebar navigation.
6. Create project management pages.
7. Create Agent Center.
8. Create Character Management.
9. Create World Management.
10. Create Episode Management.
11. Create Production Manager.
12. Create Artifact Viewer.
13. Connect frontend to FastAPI.

Deliverable:

Functional NKS Virtual Studio dashboard.

## PHASE 5 — TESTING AND STABILIZATION

Priority: Critical.

Tasks:

1. Unit testing.
2. API integration testing.
3. Agent output validation.
4. Workflow testing.
5. Database persistence testing.
6. Error handling testing.
7. Retry testing.
8. Cost tracking testing.
9. UI integration testing.
10. End-to-end production simulation.

Deliverable:

Stable MVP ready for initial production testing.

---

# 13. ACCEPTANCE CRITERIA

MVP dianggap selesai apabila:

AC-001: Seluruh service dapat dijalankan secara lokal.

AC-002: Backend dapat terhubung dengan database.

AC-003: Pengguna dapat membuat proyek.

AC-004: Pengguna dapat mengelola karakter dan dunia cerita.

AC-005: Pengguna dapat membuat episode.

AC-006: Tujuh AI agents dapat dipanggil.

AC-007: Output setiap agen tervalidasi.

AC-008: Workflow n8n dapat menjalankan urutan produksi.

AC-009: Hasil agen tersimpan dalam database.

AC-010: QC dapat mengevaluasi hasil produksi.

AC-011: Dashboard dapat menampilkan status produksi.

AC-012: Sistem dapat mencatat penggunaan token dan estimasi biaya.

AC-013: Sistem dapat menangani kegagalan dan retry.

AC-014: Data tetap tersedia setelah container direstart.

AC-015: Tidak ada publikasi otomatis tanpa persetujuan pengguna.

---

# 14. INSTRUCTIONS FOR AI CODING AGENT

Anda bertindak sebagai Senior Full-Stack Engineer, AI Systems Architect, Database Engineer, dan Technical Lead untuk membangun Nara & Kawan Semesta Virtual Studio.

Ikuti instruksi berikut:

1. Gunakan PRD ini sebagai sumber utama kebutuhan produk.
2. Jangan mengubah keputusan teknologi tanpa alasan teknis yang kuat.
3. Bangun aplikasi secara bertahap berdasarkan roadmap.
4. Jangan mencoba membangun semua fitur sekaligus.
5. Prioritaskan foundation sebelum fitur tambahan.
6. Gunakan clean, modular, dan maintainable code.
7. Terapkan API-first architecture.
8. Pisahkan frontend, backend, database, agent runtime, dan workflow.
9. Gunakan structured output untuk seluruh AI agents.
10. Pastikan semua output agen dapat disimpan dan ditelusuri.
11. Jangan mengarang hasil generasi gambar atau video.
12. Jangan membuat fitur yang belum tercantum dalam scope MVP tanpa persetujuan.
13. Jangan menghapus data atau mengubah migration yang sudah diterapkan tanpa prosedur yang aman.
14. Jangan meninggalkan endpoint atau tombol UI yang hanya berupa placeholder tanpa menjelaskan status implementasinya.
15. Implementasikan testing untuk setiap modul penting.

## Coding Execution Rules

Sebelum mulai coding:

A. Analisis PRD.

B. Buat implementation plan.

C. Buat struktur repository.

D. Identifikasi dependency.

E. Buat daftar file yang akan dibuat.

F. Tentukan urutan implementasi.

Saat coding:

A. Kerjakan satu modul pada satu waktu.

B. Jalankan testing setelah setiap modul.

C. Periksa error dan perbaiki sebelum lanjut.

D. Dokumentasikan konfigurasi.

E. Pastikan integrasi antarmodul berfungsi.

Setelah setiap fase:

A. Laporkan file yang dibuat.

B. Laporkan fitur yang sudah berjalan.

C. Laporkan hasil testing.

D. Laporkan masalah yang belum diselesaikan.

E. Berikan instruksi menjalankan aplikasi.

## First Task

Jangan langsung membangun seluruh aplikasi.

Mulailah dengan PHASE 1 — FOUNDATION.

Langkah pertama:

1. Analisis kebutuhan foundation.
2. Buat struktur repository.
3. Buat Docker Compose.
4. Buat konfigurasi environment.
5. Buat PostgreSQL dan pgvector.
6. Buat FastAPI.
7. Buat database connection.
8. Buat migration awal.
9. Buat health check endpoint.
10. Jalankan dan verifikasi seluruh service.

Setelah PHASE 1 selesai, berhenti dan berikan laporan implementasi serta hasil pengujian sebelum melanjutkan ke PHASE 2.

**Prioritas utama: membangun sistem yang benar-benar berjalan, bukan sekadar membuat tampilan atau menghasilkan source code tanpa pengujian.**

---

# 15. FINAL PRODUCT DEFINITION

Nara & Kawan Semesta Virtual Studio adalah platform produksi animasi AI yang memiliki satu pusat kendali dan sejumlah AI agents spesialis.

Pada MVP, platform harus mampu menerima ide episode, menyusun rencana produksi, mengembangkan konsep kreatif, membuat naskah, menyusun spesifikasi karakter, menghasilkan storyboard dan prompt visual, kemudian mengevaluasi hasil melalui Quality Control Agent.

Semua proses harus dapat dikelola melalui web dashboard, dijalankan secara lokal, disimpan dalam database, dan dipantau melalui workflow n8n.

Fondasi ini harus siap dikembangkan menjadi AI Animation Studio dengan 15 agents dan kemampuan produksi animasi end-to-end pada fase berikutnya.

**END OF PRODUCT REQUIREMENTS DOCUMENT**
