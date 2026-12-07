# SCIO Slice Plan — Brief A: Assets, Playlists, Schedules & Screens

> **Chosen Brief:** **Brief A — Assets, Playlists, Schedules, and Screens**
> **Trial Account Used:** `lmnhat1104@gmail.com` (`Nhật Lê Minh`, Pro Plus Free Trial — 1 paired Windows Electron screen `Minhnhat Laptop`, `CafeHoaMoc` folder with PDF/Designer files, `HoaMoc Cafe` playlist, and `Hoa moc Cafe` schedule)
> **Target Team:** 7 Full-Time Members (1 Tech Lead / Fullstack Developer, 2 Backend Developers, 2 Frontend Developers, 2 QA)
> **Phase 1 Timeline:** **12 Weeks (6 two-week sprints)** + **6 Weeks Phase 2 Expansion**

---

## 1. Why I Chose Brief A

I chose **Brief A (Assets, Playlists, Schedules, and Screens)** because it covers the core value loop of a digital signage product: uploading files to the web portal, organizing them into playlists and schedules, and showing them reliably on real screens. This slice also lets me plan the full end-to-end flow (Backend + Frontend + Player), rather than focusing mainly on portal permissions like Brief B.

---

## 2. Hands-On Experience in SCIO (`app.optisigns.com`)

I tested SCIO directly using my trial account `lmnhat1104@gmail.com` (installed the Windows app and paired `Minhnhat Laptop`, created the `CafeHoaMoc` folder with PDF/Designer files, built the `HoaMoc Cafe` playlist, and created the `Hoa moc Cafe` schedule). Below are my observations and the tech choices they lead to:

| Area | What I Observed in SCIO | Technical Direction & Tools |
| :--- | :--- | :--- |
| **Account & Limits** | The Pro Plus trial limits paired screens (`1/2 screens`), allows uploading up to 50 files at once (max 1 GB each), and ties storage limits to the plan/screen count. | **NestJS + PostgreSQL** to enforce plan limits; **S3 Presigned Multipart Upload** so the browser uploads files straight to Object Storage without passing through the API server. |
| **Files / Assets** | Works like Google Drive: organized in folders, supports images, videos, and documents (PDF/Office), and allows local drag-and-drop or importing from Google Drive, Dropbox, and OneDrive. Uploaded files show a processing status (PDFs count pages automatically), with preview, download, duplicate, `Live/Expire` scheduling, `Replace Asset` (auto-updates everywhere it is used), and a 30-day `Trash`. | Separate **Background Worker (NestJS + BullMQ/Redis)** using **Sharp / FFmpeg / LibreOffice** for thumbnails, videos, and documents; versioned CDN URLs on `Replace Asset` to avoid stale cache; soft delete (`deleted_at`) for the 30-day Trash. |
| **Playlists** | Clear 3-column layout: playlist list on the left, editor in the middle, and file library on the right for drag-and-drop. Supports reordering, auto-save with `Undo/Redo`, per-item duration (min 4 seconds, and multi-page PDFs scale by page count), transitions, display scaling (`Fit/Stretch/Zoom`), `Shuffle`, background music, share links with password/expiry, and `Push to Screens` with a built-in live preview. | **React 18 + Zustand** (editor state, Undo/Redo, auto-save), **`@dnd-kit`** for drag-and-drop and sorting; **1 shared React Player Engine** used for both the web preview and the device player app. |
| **Schedules** | Clean calendar view with 3 modes — **Month / Week (default) / Day** — where you drag time slots to assign an Asset or Playlist. Supports daily/weekly/monthly or custom repeat rules, warns on overlaps (one-time events beat recurring ones), plays `Default Content` in empty gaps, and runs in each screen's local time. | **FullCalendar (`@fullcalendar/react`)** for the calendar UI, paired with **`rrule`** to store local times + repeat rules in PostgreSQL so devices can run schedules even while offline. |
| **Screens & Player** | Install the Windows app, read the 6-character code on screen, and enter it on the web portal to pair. From the portal you see Online/Offline status, pick content (`Asset / Playlist / Schedule / Stop`), rotate (`0/90/180/270°`), adjust volume/brightness, set polling & heartbeat intervals, preload media for offline playback, and send remote commands (identify / reload screen). | **NestJS WebSocket (`Socket.IO`) + HTTP Polling fallback** for reliable updates; **Redis TTL** to track Online/Offline heartbeats; **Electron** desktop app (Windows/macOS/Linux) for local disk caching and offline playback. |

---

## 3. Scope Breakdown

To ship a solid end-to-end version quickly (from file upload to real playback on a paired screen) without trying to build everything at once, I split the work into three parts:

### 3.1. Phase 1 — First Production Release (Weeks 1–12)

#### Assets (File Management)
- Upload files directly from the user's computer (drag-and-drop or file picker, up to 50 files at once, max 1 GB per file) with plan storage checks.
- Support images, videos, and documents (PDF, Word, PowerPoint, Excel); process files in the background to generate thumbnails and count document pages.
- Search, filter by file type, sort, preview, download, rename, duplicate, and replace thumbnails.
- Replace files (`Replace Asset` with the same media type) and automatically update every playlist and schedule using that file.
- View which playlists use an asset; set go-live and expiration times (`Live/Expire`) with an option to auto-delete after expiration.
- Organize with nested folders, select multiple files for bulk actions, and keep deleted files in a 30-day Trash.

#### Playlists
- 3-column editor (playlist list, active playlist, right-hand asset picker) with auto-save and `Undo/Redo`.
- Drag-and-drop to add and reorder items; set play duration per item (at least 4 seconds, and at least `pages × 4 seconds` for multi-page documents) or edit durations in bulk.
- Playlist-wide settings: display scaling (`None/Fit/Stretch/Zoom`), `Shuffle`, transition effect and speed, max duration, and MP3 background music.
- Per-item settings: custom transition, mute video, repeat interval (`Play Every`), and tags.
- Account-wide default playlist settings, duplicate, `Used In` list, folder management, and 30-day Trash.
- `Push To Screens` in 3 modes: push now, schedule for later (with optional end time), or temporary takeover that returns to the previous content — with a live preview in the modal.

#### Schedules
- Calendar with 3 views (**Month / Week / Day**) and drag-to-select time slots to assign an Asset or Playlist.
- Common repeat options (daily, weekly, monthly, weekdays, weekends) plus custom repeat rules.
- Automatic playback in each screen's local time zone.
- Overlap warnings and clear priority rules (one-time events override recurring events; newer recurring events override older ones).
- `Default Content` for empty time gaps (at either the schedule level or account level).
- Duplicate schedules, folders, 30-day Trash, push to screens, and preview at a chosen date/time.

#### Screens & Player App
- Pair screens with a 6-character code (including optional lowercase support) and unpair with a `DELETE` confirmation step.
- List and grid views showing **Online / Offline** status (devices send a heartbeat every 30 seconds; marked Offline after 10 minutes of silence).
- Organize screens in folders, add tags, and run bulk actions (edit content, move, delete).
- Screen settings: choose content (`Asset / Playlist / Schedule / Stop Playing`), scaling, rotation (`0/90/180/270°`), volume/mute, preload media for offline use, show downloading/offline icons, and adjust check-in intervals.
- View device info and send remote commands: `Identify Screen` and `Refresh & Relaunch`.

#### Player Platforms Chosen for Phase 1
Build **1 shared playback engine in React 18** for two platforms first:
- **Web Player (Browser):** Runs directly in a browser with no install needed, and doubles as the live preview inside the web portal.
- **Desktop App (Electron for Windows, macOS, Linux):** Matches the real SCIO Windows app I tested, adding local disk caching for offline playback, auto-start on boot, fullscreen mode, and automatic app updates.

---

### 3.2. Phase 2 — Post-Launch Expansion (Weeks 13–18)
- **Cloud File Imports:** Google Drive, Dropbox, OneDrive, and Camera capture *(deferred because they require third-party login flows and background download workers; local upload covers most day-one needs)*.
- **Advanced Playlists:** Nested playlists (playlist inside a playlist), per-item schedules, and screen/tag targeting rules.
- **External Sharing:** Share links for playlists/folders with passwords, expiry dates, email notifications, and playlist activity reports.
- **Multi-Screen Sync (`Sync Play`):** Keep adjacent screens switching content at the exact same moment.
- **More Player Platforms & Hardware Controls:** Native apps for Android TV / Fire TV / Raspberry Pi / Smart TVs (Samsung, LG), automated TV power schedules, playback reports (`Proof of Play`), and `Map View`.

---

### 3.3. Out of Scope (Not Part of Brief A)
- Non-file assets: built-in apps (Weather, YouTube, Social Media), `Designer/Templates`, automated `Feeds`, and `Split Screen`.
- Team management, roles, and folder permissions *(Brief B)*.
- Online payment/billing flows *(plan limits are simply stored in the database)*.
- Extra hardware add-ons (AI Camera, IoT sensors) and live remote desktop control.

---

## 4. Technical Architecture & Tech Stack

### 4.1 Backend (NestJS), Docker Setup & Service List

**Architecture Choice:** Use **1 clean NestJS (TypeScript) codebase** split into clear feature modules, packaged with **Docker** into **2 separate runtime processes**:
- **`scio-api`** (REST API + Device Gateway module for WebSocket/Polling/Heartbeat — kept in 1 container at launch for simplicity, and ready to split into its own container once we pass ~5,000 screens).
- **`scio-media-worker`** (same NestJS codebase, but run as a separate container from day one to isolate heavy video/PDF processing).

**Docker & Internal Network Strategy:**
- **Local / Staging / Early Production:** Run all containers with **Docker Compose** on one internal Docker network (talking by service name, such as `scio-postgres:5432` and `scio-redis:6379`).
- **Larger Production Scale:** Deploy the exact same Docker images across multiple servers inside a **Cloud VPC** + Managed PostgreSQL/Redis with no code changes.
- **Stateless Design:** Never store files or shared state on local container disks/RAM — files live in **S3/R2** and shared state lives in **Redis** so we can run multiple `scio-api` containers side by side.

**Unified Service, Port & Role Table:**

| Component / Service | Port | Main Role | Why We Use It |
| :--- | :---: | :--- | :--- |
| **`scio-lb`** *(Nginx / AWS ALB)* | `80 / 443` *(Public)* | Single entry point: handles HTTPS, serves static `scio-portal` files (`dist/`), load-balances traffic, and forwards WebSockets to `scio-api`. | Hides internal services from the internet, enables zero-downtime deploys, and runs health checks. |
| **`scio-portal`** *(React 18 + Vite — Static build)* | *No separate container* | Admin web portal (`app.optisigns.com`) and Web Player UI. | Vite builds static files (`dist/`) deployed via script to the Nginx (`scio-lb`) serve folder — simple, no extra container or port needed. |
| **`scio-api`** *(NestJS — REST + Device Gateway)* | `4000` *(Internal)* | Handles REST API (Auth, Quotas, CRUD, Presigned URLs, Manifests) and TV traffic (WebSocket, 30s Heartbeat, 8s Polling). | Keeps Phase 1 simple with consistent PostgreSQL transactions; ready to split the Gateway out past 5,000 screens. |
| **`scio-media-worker`** *(NestJS — Separate container)* | *No port exposed* | Background worker pulling jobs from **BullMQ (Redis)**: thumbnails (`Sharp`), PDF/Office (`LibreOffice`), videos (`FFmpeg`), and scheduled pushes. | Isolated in its own container so heavy 1 GB files never slow down or crash `scio-api`. |
| **`scio-postgres`** *(PostgreSQL 16)* | `5432` *(Internal)* | Stores core data: accounts, folders, file metadata, playlists, schedules, and screens. | Reliable relational data plus flexible `JSONB` columns for settings. |
| **`scio-redis`** *(Redis 7)* | `6379` *(Internal)* | **BullMQ** queues, **Pub/Sub** for multi-node Socket.IO, Pairing codes (15m TTL), Heartbeats (10m TTL), and Manifest/`ETag` cache. | Syncs state across multiple `scio-api` containers and cuts DB heartbeat writes by >90%. |
| **Object Storage & CDN** *(AWS S3/R2 + CloudFront/Cloudflare)* | `443` *(Cloud)* | Stores uploaded media files (≤ 1 GB each) and delivers them from cache nodes close to each store. | Containers do not keep local files; browser uploads skip API RAM; CDN speeds up video downloads to TVs. |

### 4.2 High-Level Architecture Diagram

```mermaid
flowchart LR
    subgraph Clients["Clients (Internet)"]
        Portal["Admin Browser (Web Portal)"]
        WebPlayer["Web Player / Preview iframe"]
        Electron["Electron Desktop Player (Win / Mac / Linux)"]
    end

    subgraph Edge["Cloud Storage & CDN (:443)"]
        CDN["CDN (CloudFront / Cloudflare)\nMedia Delivery for TVs"]
        S3["Object Storage (AWS S3 / Cloudflare R2)"]
    end

    subgraph DockerNet["Docker Network / Cloud VPC (Internal)"]
        LB["scio-lb :80/:443\n(Nginx / AWS ALB + Static dist/)"]
        API["scio-api :4000\n(NestJS: REST API + Device Gateway WS/Poll)"]
        Worker["scio-media-worker\n(NestJS Worker: Sharp / FFmpeg / LibreOffice)"]
        PG[("scio-postgres :5432\n(PostgreSQL 16)")]
        Redis[("scio-redis :6379\n(Redis 7: Queue / PubSub / TTL / Cache)")]
    end

    Portal -- "HTTPS :443" --> LB
    WebPlayer -- "WSS / HTTPS :443" --> LB
    Electron -- "WSS / HTTPS :443" --> LB

    LB -- "HTTP / WSS :4000" --> API
    Portal -- "Presigned Multipart Upload (<= 1 GB)" --> S3

    API -- "TCP :5432" --> PG
    API -- "TCP :6379 (Queue / PubSub / Cache)" --> Redis
    Redis -- "BullMQ Jobs" --> Worker
    Worker -- "Read raw / Write processed" --> S3
    Worker -- "TCP :5432" --> PG

    WebPlayer -- "Download media :443" --> CDN
    Electron -- "Download & Disk Cache :443" --> CDN
    CDN --> S3
```

### 4.3 Frontend Stack: React 18

- **Core:** **React 18 + TypeScript + Vite** for fast development and smooth search/filtering across large file lists.
- **Server State:** **TanStack Query v5** for API caching, instant UI updates (rename, favorite, reorder), and automatic refresh of screen Online/Offline status.
- **Editor State:** **Zustand** (with Undo/Redo history) for the **3-column Playlist Editor** with debounced auto-save and `Changes Saved` / `Retry` status.
- **Drag & Drop:** **`@dnd-kit/core` + `@dnd-kit/sortable`** for dragging files from the right panel into a playlist and reordering items with mouse or keyboard.
- **Calendar & Repeat Rules:** **FullCalendar (`@fullcalendar/react`)** (Month/Week/Day views + drag-to-create) paired with **`rrule`** so the portal and player share the exact same recurrence logic.
- **Large Uploads:** **Presigned S3 Multipart Upload** (10 MB chunks, parallel upload with retry) supporting 50 files × 1 GB without loading the API server.
- **Shared Player Package (`packages/player-engine`):** One React 18 playback engine reused in 3 places:
  1. The live Preview modal inside the portal,
  2. The standalone Web Player, and
  3. The Electron Desktop Player (which adds local disk cache, boot auto-start, fullscreen mode, and remote reload).

---

## 5. Data Model & End-to-End Flow

### 5.1 Relational Data Model (PostgreSQL 16)

```mermaid
erDiagram
    ACCOUNTS {
        id uuid PK
        plan_tier varchar
        max_screens int
        max_file_bytes bigint
        storage_quota_bytes bigint
        storage_used_bytes bigint
        default_playlist_settings jsonb
        default_schedule_content jsonb
    }

    FOLDERS {
        id uuid PK
        account_id uuid FK
        parent_id uuid FK
        resource_type varchar
        name varchar
        deleted_at timestamp
    }

    ASSETS {
        id uuid PK
        account_id uuid FK
        folder_id uuid FK
        name varchar
        media_type varchar
        status varchar
        version int
        storage_key text
        cdn_url text
        thumbnail_url text
        mime_type varchar
        file_size_bytes bigint
        width int
        height int
        duration_sec int
        page_count int
        page_durations jsonb
        live_expire_config jsonb
        tags jsonb
        deleted_at timestamp
    }

    PLAYLISTS {
        id uuid PK
        account_id uuid FK
        folder_id uuid FK
        name varchar
        color varchar
        options jsonb
        version int
        deleted_at timestamp
    }

    PLAYLIST_ITEMS {
        id uuid PK
        playlist_id uuid FK
        asset_id uuid FK
        position int
        duration_sec int
        item_options jsonb
    }

    SCHEDULES {
        id uuid PK
        account_id uuid FK
        folder_id uuid FK
        name varchar
        default_content_type varchar
        default_content_id uuid
        version int
        deleted_at timestamp
    }

    SCHEDULE_EVENTS {
        id uuid PK
        schedule_id uuid FK
        content_type varchar
        content_id uuid
        start_local_date date
        start_local_time time
        end_local_date date
        end_local_time time
        rrule text
        scale varchar
        color varchar
        updated_at timestamp
    }

    SCREENS {
        id uuid PK
        account_id uuid FK
        folder_id uuid FK
        name varchar
        device_uuid varchar
        device_token_hash varchar
        content_type varchar
        content_id uuid
        orientation varchar
        scale varchar
        settings jsonb
        tags jsonb
        device_info jsonb
        manifest_version bigint
        last_seen_at timestamp
    }

    SCREEN_PUSHES {
        id uuid PK
        screen_id uuid FK
        mode varchar
        content_type varchar
        content_id uuid
        revert_content_type varchar
        revert_content_id uuid
        go_live_at timestamp
        expires_at timestamp
    }

    ACCOUNTS ||--o{ FOLDERS : ""
    ACCOUNTS ||--o{ ASSETS : ""
    ACCOUNTS ||--o{ PLAYLISTS : ""
    ACCOUNTS ||--o{ SCHEDULES : ""
    ACCOUNTS ||--o{ SCREENS : ""

    FOLDERS ||--o{ FOLDERS : ""
    FOLDERS ||--o{ ASSETS : ""
    FOLDERS ||--o{ PLAYLISTS : ""
    FOLDERS ||--o{ SCHEDULES : ""
    FOLDERS ||--o{ SCREENS : ""

    PLAYLISTS ||--o{ PLAYLIST_ITEMS : ""
    ASSETS ||--o{ PLAYLIST_ITEMS : ""

    SCHEDULES ||--o{ SCHEDULE_EVENTS : ""
    ASSETS ||--o{ SCHEDULE_EVENTS : ""
    PLAYLISTS ||--o{ SCHEDULE_EVENTS : ""

    SCREENS ||--o{ SCREEN_PUSHES : ""
```

**Key Database Notes:**
- **Shared Folders (`FOLDERS`):** One table handles folders for all 4 sections (`resource_type = asset | playlist | schedule | screen`), supporting nested folders via `parent_id`.
- **30-Day Soft Delete (`deleted_at`):** Used on `FOLDERS`, `ASSETS`, `PLAYLISTS`, and `SCHEDULES` so items can be restored from Trash; a daily cron job permanently deletes expired items after 30 days.
- **Asset Versioning (`ASSETS.version`):** Incremented on every `Replace Asset` to generate a fresh `cdn_url` so CDNs and devices never show stale files.
- **Duration Rules (`PLAYLIST_ITEMS.duration_sec`):** Must be `>= 4s`, and `>= page_count × 4s` for multi-page documents.
- **Local-Time Schedules (`SCHEDULE_EVENTS`):** Stores local wall-clock dates/times (`start_local_*`, `end_local_*`) plus an `rrule` string (null for one-time events) so devices evaluate schedules accurately offline; `updated_at` breaks overlap ties.
- **Scheduled Push & Temporary Takeover (`SCREEN_PUSHES`):** Stores temporary content and the previous content (`revert_content_*`) so BullMQ automatically switches the screen back at `expires_at`.

### 5.2 End-to-End Flow: File Upload → Playback on a Paired Screen

```mermaid
sequenceDiagram
    autonumber
    participant User as Portal User (React 18)
    participant API as scio-api (REST + WS/Poll)
    participant S3 as Object Storage (S3/R2) & CDN
    participant Worker as scio-media-worker
    participant Player as Paired Electron Player

    User->>API: POST /assets/uploads/init (name, size, mime)
    API-->>User: Return assetId + presigned multipart URLs (after quota check)
    User->>S3: PUT file chunks directly (<= 1 GB)
    User->>API: POST /assets/:id/uploads/complete
    API->>Worker: Queue media-processing job via Redis (BullMQ)
    Worker->>S3: Read raw file -> make thumbnail / count PDF pages / process video -> save output
    Note over Worker: Update scio-postgres (status=finished, pages, dims, cdn_url v1)

    User->>API: Assign Asset/Playlist/Schedule to Screen (or Push Now)
    API->>API: Build Manifest JSON (vN) & cache in scio-redis (ETag)
    API-->>Player: WebSocket: manifest_updated (fallback: 8s poll GET /device/manifest)
    Player->>API: GET /device/manifest (If-None-Match: vN-1)
    API-->>Player: 200 OK — Manifest JSON (media URLs, hashes, playlist/schedule rules)
    Player->>S3: Preload media via CDN -> verify SHA-256 -> save to local disk cache
    Player->>Player: Play loop / evaluate local rrule schedules offline
    loop Every 30 seconds (configurable 5-3600s)
        Player->>API: Heartbeat (status, playingAssetId, cache health, deviceInfo -> Redis TTL)
    end
```

### 5.3 Key Edge Cases Handled by Design
1. **Avoiding Traffic Spikes ("Push to 1,000 Screens"):** Compiled manifests are cached in Redis with `ETag` (`304 Not Modified` on unchanged 8s polls), WebSocket alerts are spread over a random **0–3 second delay (jitter)**, and all media downloads come from the CDN instead of the API server.
2. **Offline Playback:** Electron saves the latest valid Manifest JSON and media files to local disk (`userData/cache/`). If the internet drops, the player keeps looping playlists and switching `rrule` schedules using the device's local clock, showing an optional `Offline Indicator` if turned on.
3. **`Live/Expire` Rules:** When an asset expires during playback, the player skips it right away using `live_expire_config` from the manifest (even offline), while the portal shows an "Expired items" warning banner inside affected playlists and schedules.

---

## 6. Delivery Plan & Timeline

### 6.1 Team & Working Model
- **Team Size:** 7 full-time members (5 Developers + 2 QA):
  - **1 Tech Lead / Fullstack (`TL`):** System design, shared data contracts, Docker/CI setup, code reviews, and unblocking both backend and frontend.
  - **2 Backend Developers (`BE ×2`, NestJS):** One owns Core API (`scio-api`: Folders, Assets, Playlists, Schedules, Screens); one owns `scio-media-worker` (Sharp/FFmpeg/LibreOffice), S3 Multipart Upload, and the Device Gateway module (WebSocket + Polling + Redis) inside `scio-api`.
  - **2 Frontend Developers (`FE ×2`, React 18 + Electron):** Share work flexibly across the Web Portal (`scio-portal`, React 18 + Vite) and the Player App (Web Player + Electron) each sprint.
  - **2 QA (`QA ×2`):**
    - *QA #1 (Manual & Device/Offline):* Test plans, sprint regression testing on the portal and Electron apps (Windows/macOS/Linux — offline drops, 1 GB files, schedule overlaps, screen rotation).
    - *QA #2 (Automation & Performance):* Playwright E2E tests, API tests, load testing (5,000 simulated screens), and 48-hour Electron stability tests.
- **Cadence:** 6 two-week sprints (**12 weeks** for Phase 1, with ~20% buffer built into every sprint for code reviews, QA bug fixes, and integration).

### 6.2 Milestones & Ordering

*Why this order:* Build the foundation and lock the Manifest contract first (**M0**) → process real media files (**M1**) → **build Screens & Player next at M2 (before Playlists & Schedules)** to tackle the hardest risks early (pairing, WebSocket/polling, Electron offline cache) and have a real end-to-end demo by Week 6 → add Playlists (**M3**) and Schedules (**M4**) → spend **M5** on full regression, load testing, and release.

#### Roadmap Summary

| Milestone | Schedule | Main Goal |
| :--- | :--- | :--- |
| **M0: Foundation & Contracts** | Sprint 1 (Weeks 1–2) | Docker setup, CI, Auth/Quotas, unified `FOLDERS`, and Manifest schema. |
| **M1: Assets & Media Worker** | Sprint 2 (Weeks 3–4) | Large file uploads (≤ 1 GB), image/video/PDF worker, and Files/Assets page. |
| **M2: Screens & E2E Playback** | Sprint 3 (Weeks 5–6) | 6-char screen pairing, WebSocket/Polling/Heartbeat, and live Electron Player. |
| **M3: Playlists & Push-to-Screens** | Sprint 4 (Weeks 7–8) | 3-column drag-and-drop Playlist Editor, transitions, Preview, and screen push. |
| **M4: Schedules & Offline Rules** | Sprint 5 (Weeks 9–10) | FullCalendar UI, `rrule` repeats, overlap handling, and offline schedule playback. |
| **M5: Testing & Launch** | Sprint 6 (Weeks 11–12) | Full regression, 5,000-screen load test, 48h Electron soak test, and release. |
| **PHASE 1 TOTAL** | **6 Sprints (12 Weeks)** | **Full End-to-End Brief A (Web Portal + Backend + Worker + Web & Electron Player)** |

#### Detailed Work Per Milestone

**M0 — Foundation & Contracts (Weeks 1–2)**
- Set up the monorepo, `Docker Compose` (`scio-lb`, `scio-api`, `scio-media-worker`, `scio-postgres`, `scio-redis`), CI pipeline, and deploy script for static `scio-portal` files to Nginx.
- Build Auth, plan quota checks, unified `FOLDERS` table + 30-day Trash, and S3/CDN media setup.
- Lock the shared Manifest JSON schema between Backend and Player; scaffold React 18; QA writes the test plan and sets up automation.
- *Exit Criteria:* Green CI; user can log in and create/move/trash folders; Manifest contract and test plan finalized.

**M1 — Assets & Media Worker (Weeks 3–4)**
- Backend builds Presigned Multipart Upload (up to 50 files, ≤ 1 GB each), storage quota tracking, `Replace Asset` (same type + versioned URL), `Duplicate`, and `Live/Expire`.
- Build `scio-media-worker` via BullMQ/Redis (`Sharp` thumbnails, PDF page counts, `LibreOffice` Office conversion, `FFmpeg` video processing).
- Frontend completes the Files/Assets UI and scaffolds the shared Player Engine; QA tests large uploads, corrupt files, and quota limits.
- *Exit Criteria:* Drop a 500 MB MP4 and multi-page PDF → thumbnails and page counts appear → `Replace Asset` updates cleanly; upload & quota tests pass.

**M2 — Screens & E2E Playback (Weeks 5–6)**
- Backend builds 6-char Pairing (Redis 15m TTL), Device Auth, and the Device Gateway module inside `scio-api` (WebSocket + 8s `ETag` polling + 30s Heartbeat with 10m Redis TTL).
- Frontend builds the Screens page + `Edit Screen`, finishes the React 18 Player, and packages the Electron app (local disk cache, 0/90/180/270° rotation, scaling, `Identify Screen`).
- QA tests on real Windows/macOS/Linux devices (Wi-Fi disconnects, screen rotation, live content swaps).
- *Exit Criteria (Week 6 E2E Demo):* Pair a laptop with a 6-char code → assign an uploaded file → plays fullscreen rotated 90° and keeps playing when Wi-Fi is turned off.

**M3 — Playlists & Push-to-Screens (Weeks 7–8)**
- Backend builds Playlists CRUD, item ordering, duration rules (`>= 4s` and `>= pages × 4s`), Playlist/Item options, and `Push Now` / `Schedule` / `Temporarily` (`SCREEN_PUSHES` + BullMQ).
- Frontend builds the 3-column auto-saving Playlist Editor (`Zustand` Undo/Redo + `@dnd-kit`), `Push To Screens` modal with live Preview iframe, and adds smooth double-buffered transitions + MP3 background music to the Player.
- QA verifies drag-and-drop, Preview vs. real Electron playback, and temporary takeovers.
- *Exit Criteria:* Drag an image, MP4, and 2-page PDF (`min 8s`) into a playlist → Preview matches Electron → a 5-minute `Push Temporarily` automatically reverts afterward.

**M4 — Schedules & Offline Rules (Weeks 9–10)**
- Backend builds Schedules CRUD, local-time storage + `rrule` repeats (9 presets + custom), overlap warnings/priority, and `Default Content` (schedule and account level).
- Frontend builds the `FullCalendar` UI (`Month/Week/Day`) and adds offline schedule evaluation + media pre-fetching in the Player.
- QA tests multiple time zones, overlapping events, and offline schedule switching.
- *Exit Criteria:* Daily recurring playlist + one-time holiday override play at the right local time on test devices in different time zones, even offline.

**M5 — Testing & Launch (Weeks 11–12)**
- QA runs full regression testing, completes Playwright E2E coverage, runs a 5,000-screen k6 load test, and monitors a 48-hour continuous Electron soak test.
- Developers add `electron-updater`, connect monitoring/alerts (Sentry/Grafana), fix remaining issues, and launch to production.
- *Exit Criteria:* Zero critical (P0/P1) bugs; full QA sign-off; flat Electron RAM over 48 hours; manifest polling under 100 ms at 5,000 simulated screens.

```mermaid
flowchart LR
    M0["M0: Foundation & Contracts\n(Weeks 1-2)"] --> M1["M1: Assets & Media Worker\n(Weeks 3-4)"]
    M1 --> M2["M2: Screens & E2E Playback\n(Weeks 5-6)"]
    M2 --> M3["M3: Playlists & Push-to-Screens\n(Weeks 7-8)"]
    M3 --> M4["M4: Schedules & Offline Rules\n(Weeks 9-10)"]
    M4 --> M5["M5: Testing & Launch\n(Weeks 11-12)"]
    M5 --> P2["Phase 2 Expansion\n(Weeks 13-18: Cloud Imports, Nested Playlists, Sync Play, Android)"]
```

---

## 7. Key Risks & How We Reduce Them

| Risk | Severity | Mitigation Plan |
| :--- | :---: | :--- |
| **Broken 1 GB video or Office file crashes the worker** | High | Run `scio-media-worker` in its own Docker container with strict CPU/RAM limits, validate files before processing, add job timeouts + a dead-letter queue, and show a clear `Failed` status on the Assets UI. |
| **Memory leaks when Electron loops 24/7** | High | Reuse `<video>` elements and free memory after playback, cap local disk cache with LRU cleanup, run a 48-hour soak test in M5, and keep remote `Refresh & Relaunch` ready for quick recovery. |
| **Time zone bugs on recurring schedules across locations** | Medium | Never convert recurring schedule slots to fixed UTC; store local dates/times + `rrule`, evaluate using each device's local clock, and add unit tests for daylight-saving time shifts. |
| **Storage quota drift from canceled uploads or 30-day Trash** | Medium | Reserve quota on upload start, finalize on S3 upload completion, run a periodic cleanup check, and clearly count trashed files toward quota until permanently deleted. |
