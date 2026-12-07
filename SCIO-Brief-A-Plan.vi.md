# Kế hoạch Kỹ thuật SCIO Slice — Brief A: Assets, Playlists, Schedules & Screens

> **Brief đã chọn:** **Brief A — Assets, Playlists, Schedules và Screens**
> **Tài khoản dùng thử đã sử dụng:** `lmnhat1104@gmail.com` (`Nhật Lê Minh`, gói Pro Plus Free Trial — đã pair 1 màn hình Windows Electron `Minhnhat Laptop`, thư mục `CafeHoaMoc` chứa các file PDF/Designer, playlist `HoaMoc Cafe` và lịch phát `Hoa moc Cafe`)
> **Quy mô đội ngũ mục tiêu:** 7 thành viên toàn thời gian (1 Tech Lead / Fullstack Developer, 2 Backend Developers, 2 Frontend Developers, 2 QA)
> **Thời gian ra mắt Giai đoạn 1:** **12 tuần (6 sprint × 2 tuần)** + **6 tuần Giai đoạn 2 mở rộng**

---

## 1. Lý do chọn Brief A

Tôi chọn **Brief A (Assets, Playlists, Schedules và Screens)** vì đây là luồng giá trị cốt lõi của sản phẩm digital signage: từ lúc người dùng tải file lên web portal, sắp xếp thành playlist/lịch phát, cho tới khi nội dung hiển thị ổn định trên màn hình thật. Chọn lát cắt này cũng giúp thể hiện trọn vẹn tư duy làm sản phẩm end-to-end (Backend + Frontend + Player), thay vì chỉ tập trung vào phân quyền/RBAC trên giao diện quản trị như Brief B.

---

## 2. Trải nghiệm thực tế trên SCIO (`app.optisigns.com`)

Tôi đã dùng thử trực tiếp trên tài khoản `lmnhat1104@gmail.com` (cài app Windows và pair thiết bị `Minhnhat Laptop`, tạo thư mục `CafeHoaMoc` chứa file PDF/Designer, dựng playlist `HoaMoc Cafe` và lịch `Hoa moc Cafe`). Dưới đây là các quan sát thực tế và định hướng công nghệ tương ứng:

| Phân hệ | Quan sát thực tế khi sử dụng | Định hướng thiết kế & Công nghệ |
| :--- | :--- | :--- |
| **Tài khoản & Hạn mức** | Gói dùng thử Pro Plus giới hạn số màn hình được pair (`1/2 screens`), cho upload tối đa 50 file/lần (tối đa 1 GB/file), dung lượng lưu trữ tính theo gói/số màn hình. | **NestJS + PostgreSQL** kiểm tra hạn mức theo gói; dùng **S3 Presigned Multipart Upload** đẩy file thẳng từ trình duyệt lên Object Storage để không đi qua server API. |
| **Files / Assets** | Trải nghiệm giống Google Drive: quản lý theo thư mục, hỗ trợ ảnh, video và tài liệu (PDF/Office), hỗ trợ kéo-thả từ máy hoặc nhập từ Google Drive, Dropbox, OneDrive. File upload lên có trạng thái xử lý (PDF tự đếm số trang), có xem trước, tải xuống, nhân bản, cài lịch Live/Expire, thay thế file (`Replace Asset` tự cập nhật mọi nơi đang dùng) và xóa vào `Trash` lưu 30 ngày. | Tách **Worker riêng (NestJS + BullMQ/Redis)** dùng **Sharp / FFmpeg / LibreOffice** xử lý thumbnail, video và tài liệu; dùng URL CDN gắn version khi `Replace Asset` để tránh cache cũ; thiết kế xóa mềm (`deleted_at`) cho Trash 30 ngày. |
| **Playlists** | Giao diện 3 cột trực quan: danh sách playlist, khung chỉnh sửa ở giữa và kho file bên phải để kéo-thả trực tiếp. Hỗ trợ sắp xếp thứ tự, tự động lưu kèm `Undo/Redo`, chỉnh thời lượng từng mục (tối thiểu 4 giây, riêng PDF nhiều trang nhân theo số trang), tùy chỉnh hiệu ứng chuyển cảnh, tỉ lệ hiển thị (`Fit/Stretch/Zoom`), `Shuffle`, nhạc nền, chia sẻ link có mật khẩu/hết hạn và nút `Push to Screens` có khung xem trước ngay trên popup. | **React 18 + Zustand** (quản lý state editor + Undo/Redo + auto-save), **`@dnd-kit`** cho kéo-thả & sắp xếp; thiết kế **1 React Player Engine dùng chung** cho cả khung Preview trên web và app phát trên thiết bị. |
| **Schedules** | Giao diện lịch trực quan với 3 chế độ **Tháng / Tuần (mặc định) / Ngày**, kéo chọn khung giờ để gán Asset hoặc Playlist. Hỗ trợ lặp lại theo ngày/tuần/tháng hoặc tùy chỉnh, cảnh báo khi trùng lịch (ưu tiên lịch 1 lần hơn lịch lặp), phát nội dung mặc định (`Default Content`) vào khoảng trống và chạy theo giờ địa phương của từng màn hình. | **FullCalendar (`@fullcalendar/react`)** cho giao diện lịch, kết hợp thư viện **`rrule`** (chuẩn lặp RFC 5545) và lưu giờ địa phương + quy tắc lặp trong PostgreSQL để thiết bị tự tính lịch chạy kể cả khi offline. |
| **Screens & Player** | Tải app về máy Windows, mở lên nhận mã 6 ký tự rồi nhập vào web để pair. Trên web quản lý được trạng thái Online/Offline, chọn nội dung phát (`Asset / Playlist / Schedule / Stop`), xoay màn hình (`0/90/180/270°`), chỉnh âm lượng/độ sáng, cấu hình chu kỳ kiểm tra nội dung & heartbeat, bật tải trước để phát offline và gửi lệnh nhận diện/tải lại màn hình. | **NestJS WebSocket (`Socket.IO`) + HTTP Polling dự phòng** đẩy nội dung tức thì; **Redis TTL** theo dõi trạng thái Online/Offline từ heartbeat; bọc Player bằng **Electron** (Windows/macOS/Linux) để lưu cache đĩa cục bộ chạy offline. |

---

## 3. Phân chia phạm vi công việc

Để ra mắt sớm một phiên bản hoàn chỉnh (chạy xuyên suốt từ tải file lên web tới phát hình trên màn hình thật) mà không bị dàn trải, phạm vi được chia thành 3 nhóm rõ ràng:

### 3.1. Giai đoạn 1 — Phiên bản phát hành đầu tiên (Tuần 1–12)

#### Assets (Quản lý tệp)
- Tải file trực tiếp từ máy tính (kéo-thả hoặc chọn file, tối đa 50 file/lần, tối đa 1 GB/file) và kiểm tra giới hạn dung lượng theo gói tài khoản.
- Hỗ trợ ảnh, video và tài liệu (PDF, Word, PowerPoint, Excel); tự động xử lý nền để tạo ảnh thu nhỏ và đếm số trang tài liệu.
- Tìm kiếm, lọc theo loại file, sắp xếp, xem trước, tải xuống, đổi tên, nhân bản và đổi ảnh thu nhỏ.
- Thay thế file (`Replace Asset` cùng loại) và tự động cập nhật ở mọi playlist/lịch phát đang dùng file đó.
- Xem danh sách playlist đang sử dụng file; hẹn giờ bắt đầu hiển thị / hết hạn (`Live/Expire`) và tùy chọn tự xóa sau khi hết hạn.
- Tổ chức bằng thư mục lồng nhau, chọn nhiều file để thao tác cùng lúc và thùng rác lưu file đã xóa trong 30 ngày.

#### Playlists (Danh sách phát)
- Giao diện chỉnh sửa 3 cột (danh sách playlist, nội dung đang sửa, kho file bên phải), tự động lưu và hỗ trợ hoàn tác/làm lại (`Undo/Redo`).
- Kéo-thả thêm file và thay đổi thứ tự phát; chỉnh thời lượng hiển thị cho từng mục (tối thiểu 4 giây, tài liệu nhiều trang tối thiểu `số trang × 4 giây`) hoặc chỉnh hàng loạt.
- Tùy chỉnh cách phát cho cả playlist: kiểu co giãn hiển thị (`None/Fit/Stretch/Zoom`), phát ngẫu nhiên (`Shuffle`), hiệu ứng & tốc độ chuyển cảnh, thời lượng tối đa và nhạc nền MP3.
- Tùy chỉnh riêng cho từng mục: hiệu ứng chuyển cảnh riêng, tắt tiếng video, tần suất lặp lại (`Play Every`), gắn thẻ (`Tags`).
- Cài đặt playlist mặc định cho toàn tài khoản, nhân bản, xem nơi đang dùng (`Used In`), quản lý thư mục và thùng rác 30 ngày.
- Đẩy nhanh ra màn hình (`Push To Screens`) theo 3 kiểu: phát ngay, hẹn giờ phát (có hạn dừng), hoặc chiếu tạm thời rồi tự quay lại nội dung cũ — kèm khung xem trước trực tiếp.

#### Schedules (Lịch phát)
- Giao diện lịch gồm 3 chế độ xem: **Tháng / Tuần / Ngày**; hỗ trợ kéo chọn khung giờ để gán ảnh/video hoặc playlist.
- Hỗ trợ các kiểu lặp lại phổ biến (hằng ngày, hằng tuần, hằng tháng, ngày thường, cuối tuần) và tùy chỉnh chu kỳ lặp.
- Tự động phát đúng theo giờ địa phương của từng màn hình.
- Cảnh báo khi có sự kiện trùng giờ và xử lý ưu tiên rõ ràng (sự kiện chạy 1 lần ưu tiên hơn sự kiện lặp; sự kiện lặp cập nhật sau ưu tiên hơn).
- Cài đặt nội dung mặc định (`Default Content`) để chiếu vào các khoảng thời gian trống lịch (cấp từng lịch hoặc cấp tài khoản).
- Nhân bản lịch, quản lý thư mục, thùng rác 30 ngày, đẩy ra màn hình và xem trước theo thời điểm chọn sẵn.

#### Screens & Ứng dụng phát (Player)
- Ghép nối màn hình bằng mã 6 ký tự (có tùy chọn phân biệt chữ thường) và hủy ghép nối có bước xác nhận gõ `DELETE`.
- Xem danh sách/lưới màn hình, hiển thị trạng thái **Online / Offline** (thiết bị báo tín hiệu mỗi 30 giây, mất tín hiệu 10 phút chuyển sang Offline).
- Phân nhóm màn hình theo thư mục, gắn thẻ (`Tags`) và thao tác hàng loạt (sửa nội dung, di chuyển, xóa).
- Cài đặt màn hình: chọn nội dung phát (`Asset / Playlist / Schedule / Dừng phát`), tỉ lệ hiển thị, xoay màn hình (`0/90/180/270°`), âm lượng/tắt tiếng, bật tải trước để phát offline, hiện biểu tượng đang tải/mất mạng, tùy chỉnh chu kỳ kiểm tra nội dung.
- Xem thông tin thiết bị và gửi lệnh từ xa: hiện tên nhận diện màn hình (`Identify Screen`) và tải lại/khởi động lại ứng dụng (`Refresh & Relaunch`).

#### Nền tảng ứng dụng phát được chọn cho Giai đoạn 1
Xây dựng **1 bộ phát dùng chung bằng React 18** để chạy trên 2 nền tảng trước:
- **Trình duyệt web (Web Player):** chạy trực tiếp trên trình duyệt không cần cài đặt, đồng thời nhúng làm khung xem trước ngay trên trang quản trị.
- **Ứng dụng máy tính (Electron cho Windows, macOS, Linux):** giống với app thực tế đang dùng trên SCIO, hỗ trợ lưu file vào ổ cứng để phát khi mất mạng, tự mở khi khởi động máy và tự cập nhật phiên bản mới.

---

### 3.2. Giai đoạn 2 — Mở rộng sau khi ra mắt (Tuần 13–18)
- **Nhập file từ kho đám mây:** Kết nối Google Drive, Dropbox, OneDrive và chụp từ Camera *(tách ra giai đoạn 2 vì cần thêm luồng đăng nhập bên thứ 3 và tải file nền; tải file từ máy đã đáp ứng phần lớn nhu cầu ban đầu)*.
- **Playlist nâng cao:** Lồng playlist trong playlist (Nested Playlist), đặt lịch riêng cho từng mục trong playlist và lọc nội dung theo từng màn hình/thẻ.
- **Chia sẻ ra bên ngoài:** Tạo link chia sẻ playlist/thư mục có mật khẩu, ngày hết hạn, gửi email thông báo và xuất báo cáo hoạt động playlist.
- **Đồng bộ nhiều màn hình (`Sync Play`):** Đồng bộ thời điểm chuyển cảnh giữa nhiều màn hình đặt cạnh nhau.
- **Mở rộng thiết bị & điều khiển phần cứng:** App riêng cho Android TV / Fire TV / Raspberry Pi / Smart TV (Samsung, LG), lịch tắt mở nguồn TV tự động, báo cáo lượt phát (`Proof of Play`) và chế độ xem bản đồ (`Map View`).

---

### 3.3. Nằm ngoài phạm vi (Không làm trong Brief A)
- Các loại nội dung không phải file tải lên: ứng dụng tích hợp (Thời tiết, YouTube, Mạng xã hội), công cụ thiết kế mẫu (`Designer/Templates`), nguồn dữ liệu tự động (`Feeds`) và chia màn hình (`Split Screen`).
- Quản lý nhóm, vai trò và phân quyền chi tiết theo thư mục *(thuộc Brief B)*.
- Cổng thanh toán trực tuyến *(hạn mức gói tài khoản chỉ cần cấu hình trong cơ sở dữ liệu)*.
- Các tiện ích phần cứng bổ sung (AI Camera, cảm biến IoT) và điều khiển màn hình từ xa theo thời gian thực.

---

## 4. Kiến trúc kỹ thuật & Lựa chọn công nghệ

### 4.1 Backend (NestJS), Đóng gói Docker & Danh sách Service

**Quyết định kiến trúc:** Dùng **1 codebase NestJS (TypeScript)** chia module rõ ràng, đóng gói bằng **Docker** thành **2 tiến trình chạy riêng**:
- **`scio-api`** (REST API + module Device Gateway xử lý WebSocket/Polling/Heartbeat — giai đoạn đầu chạy chung 1 container cho gọn, sẵn sàng tách Gateway ra container riêng khi vượt ~5.000 màn hình).
- **`scio-media-worker`** (cùng codebase NestJS nhưng chạy container riêng ngay từ ngày đầu để cô lập các tác vụ xử lý video/PDF nặng).

**Chiến lược triển khai Docker & Mạng nội bộ:**
- **Local / Staging / Giai đoạn đầu:** Chạy các container bằng **Docker Compose** trong cùng 1 mạng nội bộ Docker (giao tiếp qua tên service `scio-postgres:5432`, `scio-redis:6379`).
- **Production quy mô lớn:** Rải đúng các Docker image đó lên nhiều máy chủ trong cùng **Cloud VPC** + Managed PostgreSQL/Redis mà không sửa code.
- **Thiết kế Stateless:** Không lưu file hay trạng thái chung trên RAM/ổ đĩa container — file đưa ra **S3/R2**, trạng thái dùng chung đưa lên **Redis** để chạy song song nhiều container `scio-api`.

**Bảng thống nhất các Service, Port & Vai trò:**

| Thành phần / Service | Port | Vai trò chính | Lý do sử dụng |
| :--- | :---: | :--- | :--- |
| **`scio-lb`** *(Nginx / AWS ALB)* | `80 / 443` *(Công khai)* | Cổng vào duy nhất: xử lý HTTPS, phục vụ trực tiếp file tĩnh `scio-portal` (`dist/`), chia tải & chuyển tiếp WebSocket vào `scio-api`. | Che giấu service nội bộ, hỗ trợ zero-downtime deploy và Health Check. |
| **`scio-portal`** *(React 18 + Vite — Static build)* | *Không chạy container riêng* | Giao diện Web Portal quản trị (`app.optisigns.com`) và Web Player. | Vite build ra file tĩnh (`dist/`) và sử dụng script deploy lên server tại thư mục Nginx (`scio-lb`) serve — gọn nhẹ, không tốn thêm container hay port. |
| **`scio-api`** *(NestJS — REST + Device Gateway)* | `4000` *(Nội bộ)* | Xử lý REST API (Auth, Quota, CRUD, Presigned URL, Manifest) và giao tiếp TV (WebSocket, Heartbeat 30s, Polling 8s). | Gộp chung giai đoạn đầu cho gọn và giữ giao dịch nhất quán trên PostgreSQL; sẵn sàng tách Gateway riêng khi >5.000 màn hình. |
| **`scio-media-worker`** *(NestJS — Container riêng)* | *Không mở port* | Worker chạy nền đọc job từ **BullMQ (Redis)**: tạo thumbnail (`Sharp`), xử lý PDF/Office (`LibreOffice`), video (`FFmpeg`) và Push hẹn giờ. | Bắt buộc tách tiến trình riêng để file nặng ≤ 1 GB không ngốn CPU/RAM hay làm sập `scio-api`. |
| **`scio-postgres`** *(PostgreSQL 16)* | `5432` *(Nội bộ)* | Lưu dữ liệu quan hệ: tài khoản, thư mục, metadata file, playlist, lịch phát và danh sách màn hình. | Đảm bảo toàn vẹn dữ liệu quan hệ và linh hoạt lưu cấu hình bằng JSONB. |
| **`scio-redis`** *(Redis 7)* | `6379` *(Nội bộ)* | Hàng đợi **BullMQ**, **Pub/Sub** cho Socket.IO nhiều node, mã Pairing (TTL 15p), Heartbeat (TTL 10p) và cache Manifest/`ETag`. | Đồng bộ trạng thái giữa nhiều container `scio-api` và giảm >90% lượt ghi DB. |
| **Object Storage & CDN** *(AWS S3/R2 + CloudFront/Cloudflare)* | `443` *(Cloud)* | Lưu file media (≤ 1 GB/file) và phân phối qua trạm cache gần cửa hàng. | Container không lưu file cục bộ; upload thẳng từ trình duyệt tránh tốn RAM API; CDN giúp TV tải video nhanh. |

### 4.2 Sơ đồ kiến trúc tổng thể

```mermaid
flowchart LR
    subgraph Clients["Tầng Client (Internet)"]
        Portal["Trình duyệt quản trị (Web Portal)"]
        WebPlayer["Web Player / Preview iframe"]
        Electron["Electron Desktop Player (Win / Mac / Linux)"]
    end

    subgraph Edge["Cloud Storage & CDN (:443)"]
        CDN["CDN (CloudFront / Cloudflare)\nPhân phối Media cho TV"]
        S3["Object Storage (AWS S3 / Cloudflare R2)"]
    end

    subgraph DockerNet["Docker Network / Cloud VPC (Mạng nội bộ)"]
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
    Worker -- "Đọc gốc / Ghi bản xử lý" --> S3
    Worker -- "TCP :5432" --> PG

    WebPlayer -- "Tải media :443" --> CDN
    Electron -- "Tải & Cache đĩa :443" --> CDN
    CDN --> S3
```

### 4.3 Kiến trúc Frontend: React 18

- **Nền tảng lõi:** **React 18 + TypeScript + Vite** (HMR nhanh, tận dụng concurrent rendering như `useTransition` để lọc/tìm kiếm mượt mà qua hàng nghìn file asset).
- **Quản lý Server State:** **TanStack Query v5** — cache dữ liệu khai báo, cập nhật lạc quan (optimistic UI khi đổi tên, gắn sao, đổi thứ tự) và tự động làm mới trạng thái Online/Offline của màn hình.
- **Quản lý Editor State phức tạp:** **Zustand** (kèm middleware Undo/Redo) điều khiển **Playlist Editor 3 cột** (lưu tự động có debounce kèm chỉ báo `Changes Saved` / `Error + Retry` giống SCIO).
- **Kéo-thả (Drag & Drop):** **`@dnd-kit/core` + `@dnd-kit/sortable`** — hỗ trợ mượt cả kéo chéo từ bảng Assets vào Playlist lẫn sắp xếp dọc bằng bàn phím (`Space` + phím mũi tên giống hệt SCIO).
- **Lịch & Quy tắc lặp:** **FullCalendar (`@fullcalendar/react`)** (3 chế độ Month/Week/Day + kéo chọn khung giờ) kết hợp thư viện **`rrule`** để hiển thị bản xem trước chuỗi lặp RFC 5545 và dùng chung logic đánh giá lịch với Player.
- **Upload file dung lượng lớn:** **Presigned S3 Multipart Upload** (chia mảnh 10 MB, tải song song 3–5 mảnh, hỗ trợ tạm dừng/thử lại) cho phép tải 50 file × 1 GB mà không đi qua bộ nhớ của API server.
- **Gói Player dùng chung (`packages/player-engine`):** Một engine phát thuần React 18 được tiêu thụ bởi cả 3 nơi:
  1. Modal Preview trong Portal (`iframe` / component nhúng),
  2. Web Player độc lập (`player.<domain>`), và
  3. Electron Desktop Player (bổ sung cache ổ cứng `fs`, tự khởi chạy cùng OS, khóa kiosk, điều khiển âm lượng/độ sáng/khởi động lại).

---

## 5. Mô hình dữ liệu & Luồng End-to-End cốt lõi

### 5.1 Mô hình dữ liệu quan hệ (PostgreSQL 16)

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

**Lưu ý thiết kế quan trọng:**
- **Thư mục thống nhất (`FOLDERS`):** Dùng chung 1 bảng cho cả 4 phân hệ (`resource_type = asset | playlist | schedule | screen`), hỗ trợ thư mục lồng nhau qua `parent_id` (truy vấn cây bằng recursive CTE / `ltree`).
- **Xóa mềm 30 ngày (`deleted_at`):** Áp dụng cho `FOLDERS`, `ASSETS`, `PLAYLISTS`, `SCHEDULES` để khôi phục từ Trash; cron job dọn vĩnh viễn sau 30 ngày.
- **Thay file & phiên bản (`ASSETS.version`):** Mỗi lần `Replace Asset` tăng `version` để sinh `cdn_url` mới, tránh lỗi cache trên CDN và thiết bị.
- **Ràng buộc thời lượng (`PLAYLIST_ITEMS.duration_sec`):** Bắt buộc `>= 4s` và `>= page_count × 4s` đối với tài liệu nhiều trang.
- **Lịch theo giờ địa phương (`SCHEDULE_EVENTS`):** Lưu ngày/giờ địa phương (`start_local_*`, `end_local_*`) kèm chuỗi `rrule` (null nếu chạy 1 lần) để thiết bị tự tính lịch offline theo múi giờ cục bộ; dùng `updated_at` để chọn bản mới hơn khi trùng lịch.
- **Push hẹn giờ & chiếm màn hình tạm thời (`SCREEN_PUSHES`):** Lưu thông tin nội dung phát tạm thời và nội dung gốc (`revert_content_*`) để BullMQ tự động hoàn tác khi đến `expires_at`.

### 5.2 Luồng End-to-End: Thả file vào Portal → Phát trên màn hình đã Pair

```mermaid
sequenceDiagram
    autonumber
    participant User as Người dùng Portal (React 18)
    participant API as scio-api (REST + WS/Poll)
    participant S3 as Object Storage (S3/R2) & CDN
    participant Worker as scio-media-worker
    participant Player as Electron Player đã Pair

    User->>API: POST /assets/uploads/init (name, size, mime)
    API-->>User: Trả assetId + presigned multipart URLs (sau khi kiểm tra quota)
    User->>S3: PUT trực tiếp từng mảnh file (<= 1 GB)
    User->>API: POST /assets/:id/uploads/complete
    API->>Worker: Đẩy job media-processing qua Redis (BullMQ)
    Worker->>S3: Tải file gốc -> tạo thumbnail / tách trang PDF / xử lý video -> ghi bản xử lý
    Note over Worker: Cập nhật scio-postgres (status=finished, pages, dims, cdn_url v1)

    User->>API: Gán Asset/Playlist/Schedule cho Screen (hoặc Push Now)
    API->>API: Biên dịch Manifest JSON (vN) & cache scio-redis (ETag)
    API-->>Player: WebSocket: manifest_updated (dự phòng: poll 8s GET /device/manifest)
    Player->>API: GET /device/manifest (If-None-Match: vN-1)
    API-->>Player: 200 OK — Manifest JSON (URL media, hash, luật playlist/schedule)
    Player->>S3: Tải trước media qua CDN -> kiểm tra SHA-256 -> lưu cache đĩa cục bộ
    Player->>Player: Phát vòng lặp / tự đánh giá lịch rrule theo giờ địa phương khi offline
    loop Mỗi 30 giây (tùy chỉnh 5-3600s)
        Player->>API: Heartbeat (trạng thái, playingAssetId, cache, deviceInfo -> lưu Redis TTL)
    end
```

### 5.3 Các bài toán biên (Edge Cases) được thiết kế sẵn phương án xử lý
1. **Tránh bão tải (Thundering Herd) khi "Push tới 1.000 màn hình":** Manifest đã biên dịch cho Playlist/Schedule dùng chung được cache theo hash trên Redis/CDN; thông báo WebSocket được rải với độ trễ ngẫu nhiên **0–3 giây (jitter)**, kết hợp `ETag` (`304 Not Modified`) cho polling 8s và CDN edge cho file media nên origin server không bao giờ bị quá tải.
2. **Chống mất mạng (Offline Resilience):** Electron lưu Manifest JSON hợp lệ mới nhất cùng toàn bộ file media đã tải tại thư mục cục bộ (`userData/cache/`). Khi mất Internet, player vẫn tiếp tục lặp playlist và tự chuyển lịch `rrule` theo đồng hồ máy cục bộ, chỉ hiện biểu tượng `Offline Indicator` nếu người dùng bật tùy chọn này.
3. **Ràng buộc `Live/Expire`:** Khi một asset hết hạn `Live/Expire` giữa vòng lặp, player lập tức bỏ qua dựa trên `live_expire_config` có sẵn trong manifest (ngay cả khi offline), đồng thời Portal hiện banner cảnh báo "Expired items" trong Playlist/Schedule liên quan.

---

## 6. Lộ trình triển khai theo giai đoạn & Ước lượng thời gian

### 6.1 Mô hình ước lượng & Giả định
- **Đội ngũ:** 7 thành viên toàn thời gian (5 Developers + 2 QA):
  - **1 Tech Lead / Fullstack (`TL`)**: kiến trúc hệ thống, khóa contract dữ liệu, hạ tầng Docker/CI, review code và hỗ trợ gỡ điểm nghẽn cả BE lẫn FE.
  - **2 Backend Developers (`BE ×2`, NestJS)**: 1 người phụ trách Core API (`scio-api`: Folders, Assets, Playlists, Schedules, Screens), 1 người phụ trách `scio-media-worker` (Sharp/FFmpeg/LibreOffice), S3 Multipart Upload và module Device Gateway (WebSocket + Polling + Redis) trong `scio-api`.
  - **2 Frontend Developers (`FE ×2`, React 18 + Electron)**: linh hoạt chia nhau làm cả Web Portal (`scio-portal`, React 18 + Vite) và ứng dụng Player (Web Player + Electron) theo từng sprint.
  - **2 QA (`QA ×2`)**:
    - *QA #1 (Manual & Device/Offline):* viết test plan/test case, kiểm thử chức năng & hồi quy từng sprint trên Web Portal và ứng dụng Electron (Windows/macOS/Linux — test mất mạng, file lớn 1 GB, trùng lịch, xoay màn hình).
    - *QA #2 (Automation & Performance):* xây dựng bộ test tự động E2E (Playwright), test API, kịch bản test chịu tải (5.000 màn hình) và chạy test ngâm Electron 48 giờ liên tục.
- **Nhịp độ:** 6 sprint × 2 tuần (**12 tuần** cho Giai đoạn 1, đã bao gồm ~20% thời gian đệm trong mỗi sprint cho review code, sửa lỗi từ QA và tích hợp).

### 6.2 Chi tiết từng cột mốc (Milestone)

*Nguyên tắc sắp xếp thứ tự:* Dựng nền tảng & khóa Manifest contract trước (**M0**) → xử lý file media thật (**M1**) → **làm Screens & Player ngay ở M2 (trước Playlists & Schedules)** để giải quyết sớm rủi ro lớn nhất (pair, WebSocket/polling, cache offline Electron) và có bản demo end-to-end vào Tuần 6 → chồng lớp Playlists (**M3**) và Schedules (**M4**) → dành trọn **M5** cho hồi quy, chịu tải và phát hành.

#### Bảng tổng hợp lộ trình

| Cột mốc | Thời gian | Mục tiêu chính |
| :--- | :--- | :--- |
| **M0: Nền tảng & Contracts** | Sprint 1 (Tuần 1–2) | Dựng hạ tầng Docker, CI, Auth/Quota, bảng `FOLDERS` và khóa Manifest schema. |
| **M1: Assets & Media Worker** | Sprint 2 (Tuần 3–4) | Upload file lớn (≤ 1 GB), worker xử lý ảnh/video/PDF và hoàn thiện trang Files/Assets. |
| **M2: Screens & Lát cắt E2E** | Sprint 3 (Tuần 5–6) | Ghép nối màn hình mã 6 ký tự, WebSocket/Polling/Heartbeat và chạy thật trên Electron Player. |
| **M3: Playlists & Push-to-Screens** | Sprint 4 (Tuần 7–8) | Playlist Editor 3 cột kéo-thả, chuyển cảnh, Preview và đẩy nội dung ra màn hình. |
| **M4: Schedules & Lịch phát** | Sprint 5 (Tuần 9–10) | Lịch FullCalendar, quy tắc lặp `rrule`, xử lý trùng lịch và tự chạy lịch offline. |
| **M5: Củng cố & Ra mắt** | Sprint 6 (Tuần 11–12) | Hồi quy toàn hệ thống, test chịu tải 5.000 màn hình, test ngâm Electron 48h và phát hành. |
| **TỔNG GIAI ĐOẠN 1** | **6 Sprint (12 tuần)** | **Hoàn chỉnh End-to-End Brief A (Web Portal + Backend + Worker + Web & Electron Player)** |

#### Danh sách đầu việc chi tiết theo từng cột mốc

**M0 — Nền tảng & Contracts (Tuần 1–2)**
- Dựng Monorepo, `Docker Compose` (`scio-lb`, `scio-api`, `scio-media-worker`, `scio-postgres`, `scio-redis`), CI và script deploy file tĩnh `scio-portal` lên Nginx.
- Xây dựng Auth, kiểm tra hạn mức gói, bảng `FOLDERS` thống nhất + Trash 30 ngày và cấu hình S3/CDN cho media.
- Chốt định dạng Manifest JSON dùng chung giữa Backend và Player; dựng khung React 18; QA viết test plan & dựng khung automation.
- *Kết quả bàn giao:* CI xanh; đăng nhập và tạo/di chuyển/xóa mềm thư mục; khóa xong Manifest contract & test plan.

**M1 — Assets & Media Worker (Tuần 3–4)**
- Backend làm Presigned Multipart Upload (tối đa 50 file, ≤ 1 GB/file), kiểm soát dung lượng, `Replace Asset` (cùng loại + tăng version URL), `Duplicate` và `Live/Expire`.
- Dựng `scio-media-worker` qua BullMQ/Redis (`Sharp` tạo thumbnail, tách trang PDF, `LibreOffice` convert Office, `FFmpeg` xử lý video).
- Frontend hoàn thiện giao diện Files/Assets và dựng khung Player Engine dùng chung; QA kiểm thử upload file lớn, file lỗi và hạn mức gói.
- *Kết quả bàn giao:* Thả video MP4 500 MB & PDF nhiều trang → hiện thumbnail và số trang → `Replace Asset` cập nhật sạch sẽ; pass toàn bộ test case upload & quota.

**M2 — Screens & Lát cắt E2E (Tuần 5–6)**
- Backend làm luồng Pair mã 6 ký tự (Redis TTL 15 phút), Device Auth và module Device Gateway trong `scio-api` (WebSocket + Polling 8s `ETag` + Heartbeat 30s Redis TTL 10 phút).
- Frontend làm trang Screens + `Edit Screen`, hoàn thiện React 18 Player và đóng gói app Electron (cache đĩa cục bộ chạy offline, xoay 0/90/180/270°, scale, `Identify Screen`).
- QA kiểm thử thực tế trên thiết bị Windows/macOS/Linux (ngắt mạng, xoay màn hình, đổi nội dung).
- *Kết quả bàn giao (Demo E2E Tuần 6):* Pair laptop bằng mã 6 ký tự → gán file đã upload → phát toàn màn hình xoay 90° và chạy mượt kể cả khi tắt Wi-Fi.

**M3 — Playlists & Push-to-Screens (Tuần 7–8)**
- Backend làm CRUD Playlists, sắp xếp thứ tự, luật thời lượng (`>= 4s` và `>= số trang × 4s`), cài đặt Playlist/Item và `Push Now` / `Schedule` / `Temporarily` (bảng `SCREEN_PUSHES` + BullMQ).
- Frontend làm Playlist Editor 3 cột tự động lưu (`Zustand` Undo/Redo + `@dnd-kit`), popup `Push To Screens` kèm khung Preview iframe và nâng cấp Player hỗ trợ chuyển cảnh 2 bộ đệm + nhạc nền MP3.
- QA kiểm thử kéo-thả, đối chiếu Preview với app Electron thật và luồng chiếm màn hình tạm thời.
- *Kết quả bàn giao:* Kéo ảnh + MP4 + PDF 2 trang (`min 8s`) vào playlist → Preview khớp hệt Electron → `Push Temporarily` (5 phút) tự quay về nội dung cũ.

**M4 — Schedules & Lịch phát (Tuần 9–10)**
- Backend làm CRUD Schedules, lưu giờ địa phương + chuỗi lặp `rrule` (9 mẫu sẵn + tùy chỉnh), kiểm tra & ưu tiên trùng lịch và `Default Content` (cấp lịch + tài khoản).
- Frontend làm giao diện `FullCalendar` (`Month/Week/Day`) và bổ sung bộ tự đánh giá lịch offline + tải trước media trên Player.
- QA kiểm thử đa múi giờ, các trường hợp trùng lịch và chạy lịch khi ngắt mạng.
- *Kết quả bàn giao:* Lịch lặp hằng ngày + sự kiện 1 lần phát đúng giờ địa phương trên các thiết bị khác múi giờ, kể cả khi offline.

**M5 — Củng cố & Ra mắt (Tuần 11–12)**
- QA chạy kiểm thử hồi quy toàn hệ thống, hoàn tất bộ test E2E Playwright, test chịu tải k6 (5.000 màn hình) và chạy test ngâm Electron 48 giờ liên tục.
- Dev bổ sung cơ chế tự cập nhật `electron-updater`, gắn giám sát/cảnh báo (Sentry/Grafana), xử lý triệt để lỗi và phát hành production.
- *Kết quả bàn giao:* Không còn lỗi nghiêm trọng (P0/P1); QA xác nhận toàn bộ luồng; RAM Electron ổn định sau 48h; phản hồi polling dưới 100 ms ở mức tải 5.000 màn hình.

```mermaid
flowchart LR
    M0["M0: Nền tảng & Contracts\n(Tuần 1-2)"] --> M1["M1: Assets & Media Worker\n(Tuần 3-4)"]
    M1 --> M2["M2: Screens & Phát E2E\n(Tuần 5-6)"]
    M2 --> M3["M3: Playlists & Push-to-Screens\n(Tuần 7-8)"]
    M3 --> M4["M4: Schedules & Lịch phát\n(Tuần 9-10)"]
    M4 --> M5["M5: Củng cố & Ra mắt\n(Tuần 11-12)"]
    M5 --> P2["Giai đoạn 2 Mở rộng\n(Tuần 13-18: Cloud Pickers, Nested Playlists, Sync Play, Android)"]
```

---

## 7. Rủi ro trọng yếu & Phương án giảm thiểu

| Rủi ro | Mức độ | Phương án giảm thiểu cụ thể |
| :--- | :---: | :--- |
| **File video 1 GB hoặc file Office lỗi làm sập worker** | Cao | Cô lập container `scio-media-worker` với giới hạn RAM/CPU trên Docker, kiểm tra sơ bộ file trước khi xử lý, đặt timeout job + dead-letter queue và trả trạng thái `Failed` kèm thông báo lỗi rõ ràng trên UI Assets. |
| **Rò rỉ bộ nhớ (memory leak) khi Electron phát lặp 24/7** | Cao | Tái sử dụng thẻ `<video>` & giải phóng bộ nhớ sau khi phát, giới hạn dung lượng cache đĩa cục bộ theo LRU, chạy test ngâm tự động 48 giờ ở M5, và có sẵn lệnh từ xa `Refresh & Relaunch` để khôi phục nhanh. |
| **Sai lệch múi giờ với lịch lặp trên nhiều chi nhánh** | Trung bình | Không quy đổi khung giờ lịch lặp sang UTC cố định; lưu ngày/giờ địa phương + chuỗi `rrule`, đánh giá trực tiếp theo đồng hồ địa phương của từng thiết bị và viết unit test phủ các mốc đổi giờ. |
| **Lệch số liệu dung lượng khi upload bị hủy hoặc xóa vào Trash 30 ngày** | Trung bình | Giữ chỗ quota khi khởi tạo upload, chốt chính thức khi hoàn tất upload lên S3/R2, chạy job đối soát định kỳ, và quy định rõ file nằm trong Trash vẫn tính vào dung lượng cho tới khi xóa vĩnh viễn. |
