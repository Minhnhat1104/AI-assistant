# Tài liệu Ôn tập Technical Interview — AlphaSphere | OptiSigns

> [!IMPORTANT]
> **Thông tin buổi phỏng vấn**
> - **Vị trí:** Full Stack Software Developer (Mid / Senior Level) — AlphaSphere | OptiSigns
> - **Thời gian:** Thứ Ba, **08/12/2026 — 10:00 AM**
> - **Địa điểm:** Tầng 3, L'Mak Tower, 127 Hồng Hà, P. Đức Nhuận, TP.HCM
> - **Liên hệ HR:** Ms. Hazel — `0932 098 663`
> - **Yêu cầu đặc biệt:** Mang theo **laptop cá nhân**
> - **Gợi ý trực tiếp từ HR & Đề bài:** Tập trung sâu vào **phần Planning (SCIO Brief A)**, **các tính năng bạn chọn triển khai (và không triển khai)**, **hiểu biết thực tế về cách SCIO hoạt động hôm nay**, **phần Coding (OptiBot Mini-Clone)** và **các dự án từng tham gia**.

---

## 1. Checklist Chuẩn bị Laptop & Vệ sinh Repo (Làm ngay tối nay)

> [!CAUTION]
> **Cảnh báo bảo mật khẩn cấp:** File local chưa commit [AIAssistant_demo](file:///home/hanbiro/Desktop/Workspace/AI-assistant/AIAssistant_demo#L20) hiện đang lưu **OpenAI API key thật dạng plaintext**. Hãy xóa dòng API key này (và revoke/rotate key nếu cần) trước khi mang laptop đi phỏng vấn để tránh lộ key khi mở IDE/terminal trình chiếu.

- [ ] **Xóa API key plaintext** trong [AIAssistant_demo](file:///home/hanbiro/Desktop/Workspace/AI-assistant/AIAssistant_demo#L20); kiểm tra `git status` gọn gàng.
- [ ] **Mở sẵn tài khoản dùng thử SCIO** (`lmnhat1104@gmail.com`) tại `app.optisigns.com` — kiểm tra lại 4 thứ bạn đã tạo trong plan:
  - Màn hình Electron đã pair: `Minhnhat Laptop`
  - Thư mục Assets: `CafeHoaMoc` (chứa file PDF/Designer)
  - Playlist: `HoaMoc Cafe`
  - Schedule: `Hoa moc Cafe`
- [ ] **Kiểm tra lại ứng dụng OptiSigns Windows/Desktop Player** trên máy xem vẫn chạy được (phòng trường hợp interviewer muốn xem trực tiếp hoặc hỏi thao tác trên app).
- [ ] **Mở sẵn các tab/tài liệu để tiện chia sẻ màn hình:**
  1. [SCIO-Brief-A-Plan.vi.md](file:///home/hanbiro/Desktop/Workspace/AI-assistant/SCIO-Brief-A-Plan.vi.md) / [SCIO-Brief-A-Plan.pdf](file:///home/hanbiro/Desktop/Workspace/AI-assistant/SCIO-Brief-A-Plan.pdf)
  2. Repo GitHub & trang **GitHub Actions** (`daily-sync.yml`) hiển thị log chạy hàng ngày gần nhất
  3. **OpenAI Playground** (Assistant + Vector Store `vs_6b0a68a1c1788191b7df82537c5e9bbc`)
  4. IDE mở sẵn [main.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/main.py), [scraper.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/scraper.py), [uploader.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/uploader.py), [Dockerfile](file:///home/hanbiro/Desktop/Workspace/AI-assistant/Dockerfile)
- [ ] **Kiểm tra Docker & `uv` trên máy** chạy được (phòng trường hợp được yêu cầu chạy thử hoặc sửa nhỏ một đoạn code).
- [ ] **Sạc đầy pin + mang sạc + chuẩn bị 4G/hotspot dự phòng** (lỡ Wi-Fi phòng họp chậm hoặc chặn port).

---

## 2. TRỌNG TÂM 1: Bảo vệ Phần Planning — SCIO Brief A

Đề bài nhấn mạnh: *"We will ask why you scoped and sequenced things the way you did. Be ready to defend any number in your estimate."*
Hãy nắm chắc toàn bộ bức tranh trong [SCIO-Brief-A-Plan.vi.md](file:///home/hanbiro/Desktop/Workspace/AI-assistant/SCIO-Brief-A-Plan.vi.md) và sẵn sàng trả lời khi bị chất vấn (pushback).

### 2.1. Các con số & quyết định cốt lõi PHẢI thuộc lòng

| Hạng mục | Con số / Quyết định trong Plan | Lý do bảo vệ |
| :--- | :--- | :--- |
| **Brief đã chọn** | **Brief A** (Assets, Playlists, Schedules, Screens) | Luồng giá trị cốt lõi end-to-end của digital signage (từ upload trên Web Portal đến phát ổn định trên màn hình thật), thể hiện được cả Backend + Frontend + Player thay vì thiên về RBAC như Brief B. |
| **Đội ngũ** | **7 FTE**: 1 TL/Fullstack, 2 BE (NestJS), 2 FE (React 18 + Electron), 2 QA (1 Manual/Device/Offline + 1 Automation/Perf) | Chia song song Core API vs Media Worker/Device Gateway ở BE; chia Portal vs Player ở FE; QA tách biệt test thiết bị thực/offline và Playwright/k6/soak test. |
| **Timeline** | **12 tuần Phase 1** (6 sprint × 2 tuần, gồm ~20% buffer review/bugfix/integration) + **6 tuần Phase 2** | Đủ ra mắt bản production ổn định (kèm 2 tuần hardening M5) mà không kéo dài thời gian ra thị trường. |
| **Thứ tự Milestone** | **M0** (Nền tảng & Manifest contract) → **M1** (Assets & Media Worker) → **M2** (**Screens & Electron Player E2E ở tuần 6**) → **M3** (Playlists & Push) → **M4** (Schedules & `rrule`) → **M5** (Hardening, load test 5.000 screens, soak test 48h) | Đẩy **M2 (Screens & Player) lên trước Playlists & Schedules** để gỡ sớm rủi ro kỹ thuật lớn nhất (pairing, WS/polling, offline disk cache Electron) và có lát cắt chạy thật end-to-end ngay tuần 6. |
| **Kiến trúc Backend** | **1 codebase NestJS**, đóng gói **2 container runtime**: `scio-api` (REST + Device Gateway) & `scio-media-worker` (BullMQ: Sharp, FFmpeg, LibreOffice) | Tách riêng worker ngay ngày đầu để file nặng ≤ 1 GB không làm OOM/treo API; gộp REST + Gateway lúc đầu cho gọn và giữ transaction PostgreSQL nhất quán, tách Gateway riêng khi vượt ~5.000 screens. |
| **Hạ tầng lưu trữ & Edge** | PostgreSQL 16 (9 bảng), Redis 7 (BullMQ, Socket.IO Pub/Sub, Pairing TTL 15p, Heartbeat TTL 10p, Manifest ETag cache), S3/R2 Presigned Multipart Upload + CDN | Container hoàn toàn stateless; upload file ≤ 1 GB (tối đa 50 file/lần, chunk 10 MB, 3–5 song song) đi thẳng trình duyệt → S3/R2 không qua RAM của API. |
| **Player Phase 1** | **1 `packages/player-engine` React 18 dùng chung** cho Portal Preview, Web Player và **Electron** (Win/Mac/Linux) | Tối ưu nguồn lực 2 FE, đảm bảo Preview khớp gần như 100% thiết bị thật, hỗ trợ local disk cache chạy offline; đẩy Android/Fire TV/Smart TV sang Phase 2. |
| **Edge cases đã tính** | 1) **Thundering Herd** khi Push 1.000 màn hình (Redis/CDN manifest cache + WebSocket jitter 0–3s + `ETag`/`304` cho polling 8s); 2) **Offline Resilience** (lưu manifest + media SHA-256 ở `userData/cache/`, tự tính `rrule` theo đồng hồ máy); 3) **Live/Expire** (player tự skip khi hết hạn giữa vòng lặp ngay cả khi offline). | Chứng minh tư duy production-grade, không chỉ vẽ CRUD cơ bản. |

### 2.2. Các câu hỏi phản biện sâu (Pushback) & Hướng trả lời vững

1. **"Nếu team chỉ có 3 dev (1 BE, 1 FE, 1 QA) hoặc sếp yêu cầu ship trong 6 tuần thay vì 12 tuần, bạn cắt gì?"**
   - **Cách trả lời:** Giữ nguyên xương sống **M0 + M1 + M2** (6 tuần ra được vertical slice: upload ảnh/video cơ bản → pair Electron/Web Player → gán phát 1 asset hoặc 1 playlist đơn giản).
   - **Cắt/đẩy xuống sau:** Office conversion (`LibreOffice`), `Replace Asset`, `Live/Expire`, Trash 30 ngày, hiệu ứng chuyển cảnh nâng cao & nhạc nền MP3, `Push Temporarily / Schedule Push`, tùy chỉnh `rrule` phức tạp, và automation/soak test mở rộng.

2. **"Tại sao chọn REST + PostgreSQL trong khi OptiSigns thực tế dùng GraphQL / NoSQL?"**
   - **REST vs GraphQL:** Scope Brief A có các luồng đặc thù cho thiết bị (Presigned Upload, Device Manifest cần HTTP caching `ETag` / `304 Not Modified` qua CDN/Nginx, Polling nhẹ), REST chuẩn hóa HTTP cache cực tốt và giảm độ phức tạp bảo mật query depth; tuy nhiên phía Web Portal (màn hình nhiều quan hệ lồng nhau giữa Folder/Asset/Playlist/Screen) nếu mở rộng đa client (Mobile Admin, Public API) thì GraphQL rất mạnh và hoàn toàn có thể đặt thêm lớp GraphQL BFF hoặc dùng ngay từ đầu nếu team đã thành thạo.
   - **PostgreSQL + JSONB vs MongoDB:** Dữ liệu Brief A có quan hệ chặt (Account → Folder → Asset ↔ PlaylistItem ↔ Playlist ↔ ScheduleEvent ↔ Screen) và cần ràng buộc toàn vẹn (quota tài khoản, `Used In`, thứ tự item, transaction khi push/replace), trong khi cấu hình linh hoạt (`settings`, `options`, `device_info`) dùng `JSONB` rất gọn.

3. **"Dùng 1 bảng `FOLDERS` chung cho 4 loại (`asset | playlist | schedule | screen`) có bẫy thiết kế nào không?"**
   - **Ưu điểm:** 1 bộ cây thư mục dùng chung (recursive CTE / `ltree`), sau này làm Brief B (Folder Permissions & Sharing) không phải viết lại 4 lần.
   - **Nhược điểm & cách khóa:** Foreign Key đơn thuần (`folder_id -> folders.id`) không ngăn được việc 1 Asset trỏ nhầm vào Folder có `resource_type = 'screen'`. Khắc phục bằng **composite unique key** `(id, resource_type)` trên `FOLDERS` và FK cặp `(folder_id, resource_type)` (hoặc check constraint + trigger/service validation).

4. **"Làm sao đảm bảo `Replace Asset` không bị lỗi cache cũ trên CDN hoặc TV đang phát?"**
   - Mỗi lần thay file, tăng `ASSETS.version` (vd `v1 → v2`), lưu object key mới trên S3 (hoặc URL gắn version immutable) + cập nhật SHA-256 mới → làm mới `manifest_version` của các màn hình đang dùng asset đó (truy qua `PLAYLIST_ITEMS`, `SCHEDULE_EVENTS`, `SCREENS`).
   - Player nhận manifest mới → tải file mới vào thư mục cache tạm → verify SHA-256 → **swap atomic** rồi mới phát bản mới và dọn file cũ theo LRU. Nhờ vậy không bị rách hình giữa chừng hay dính CDN stale cache.

5. **"Kiểm soát Storage Quota thế nào khi user upload file 1 GB rồi tắt trình duyệt giữa chừng, hoặc xóa file vào Trash?"**
   - Khi gọi `POST /assets/uploads/init`: tạo bản ghi `status = 'uploading'`, cộng tạm vào `reserved_bytes` (hoặc khóa dòng `ACCOUNTS` với `SELECT ... FOR UPDATE`).
   - Khi `POST /assets/:id/uploads/complete`: đối chiếu kích thước thật từ S3 `HeadObject`, chuyển sang `storage_used_bytes` chính thức.
   - Nếu client drop giữa chừng: S3 Lifecycle Rule tự abort multipart upload sau 24h + cron đối soát giải phóng `reserved_bytes`.
   - File nằm trong Trash 30 ngày vẫn tính vào quota cho đến khi xóa vĩnh viễn (tránh user lợi dụng Trash để "lách" giới hạn dung lượng).

6. **"Khi nào cần tách Device Gateway khỏi `scio-api`? Vì sao mốc là ~5.000 màn hình?"**
   - 5.000 màn hình × heartbeat 30s ≈ 167 req/s + 5.000 kết nối WebSocket mở liên tục — 1–2 node Node.js/NestJS chịu rất nhẹ.
   - Khi vượt mốc này hoặc khi có đột biến "thundering herd" (1 tài khoản enterprise push hàng chục nghìn màn hình cùng lúc, hoặc toàn bộ màn hình reconnect đồng loạt sau sự cố mạng), tách riêng `scio-device-gateway` giúp scale độc lập theo số kết nối WS/CPU mà không ảnh hưởng tốc độ thao tác của người dùng trên Web Portal.

7. **"Xử lý lịch phát theo giờ địa phương + DST (Daylight Saving Time) thế nào?"**
   - Không convert event lặp sang UTC cố định khi lưu (vì khi sang giờ mùa hè/mùa đông sẽ bị lệch 1 tiếng). Lưu `start_local_date`, `start_local_time`, `end_local_date`, `end_local_time` + `rrule` (RFC 5545), để Player tự tính theo múi giờ cục bộ (IANA timezone) của thiết bị.
   - Xử lý edge case DST: giờ không tồn tại (spring forward, vd 02:30 nhảy sang 03:00) → đẩy sang giờ hợp lệ kế tiếp; giờ lặp lại 2 lần (fall back) → chỉ kích hoạt 1 lần theo policy nhất quán.

> [!WARNING]
> **Điểm mâu thuẫn nhỏ cần kiểm tra lại trên `app.optisigns.com` tối nay:**
> Trong [SCIO-Brief-A-Plan.vi.md](file:///home/hanbiro/Desktop/Workspace/AI-assistant/SCIO-Brief-A-Plan.vi.md#L23), bạn ghi cả **Files/Assets** và **Playlists/Schedules** đều có **Trash lưu 30 ngày**. Tuy nhiên, trong tài liệu Help Center của OptiSigns, bài [how-can-i-remove-delete-uploaded-files-or-assets.md](file:///home/hanbiro/Desktop/Workspace/AI-assistant/output/how-can-i-remove-delete-uploaded-files-or-assets.md#L19-L21) ghi **Files/Assets xóa là mất vĩnh viễn, không có Trash**, trong khi bài [how-to-create-use-playlists.md](file:///home/hanbiro/Desktop/Workspace/AI-assistant/output/how-to-create-use-playlists.md#L151) ghi **Playlists có Trash 30 ngày**.
> Hãy mở lại `app.optisigns.com` kiểm tra thực tế trên UI mới nhất (SCIO 2.0) xem Files/Assets hiện có Trash không! Nếu SCIO chưa có Trash cho Assets, hãy chủ động nói rõ khi phỏng vấn: *"Trên SCIO hiện tại em quan sát thấy [thực tế bạn check], và trong plan em cố ý thiết kế đồng nhất soft-delete Trash 30 ngày cho cả 4 phân hệ để tránh rủi ro mất dữ liệu."*

---

## 3. TRỌNG TÂM 2: Kiến thức Thực tế về SCIO (Kể cả phần NGOÀI Phase 1!)

Đề bài cảnh báo thẳng: *"In the next round we will ask detailed questions about how each one works in SCIO today, **including parts your plan does not cover**. Your answers should come from using the product, not only from reading the brief."*

Dưới đây là bảng tổng hợp chi tiết hành vi thực tế của SCIO (đối chiếu trực tiếp từ bộ tài liệu Help Center bạn đã cào về trong thư mục `output/` — nên bấm thử lại nhanh trên `app.optisigns.com` để nhớ vị trí nút):

### 3.1. Files / Assets
- **Định dạng hỗ trợ:**
  - Ảnh: `JPG, PNG, BMP, GIF`
  - Video: `MP4` (khuyến nghị codec **`H.264`** để tương thích tốt nhất với mọi phần cứng)
  - Tài liệu: `PDF, DOC, DOCX, PPT, PPTX, XLS, XLSX`, OpenOffice
- **Giới hạn & Quota thực tế:**
  - Dung lượng 1 file upload: tối đa **1 GB** mặc định (có thể liên hệ support mở rộng), upload nhiều nhất **50 file/lần**.
  - Lưu trữ tài khoản: **10 GB / paid screen** (vd gói 5 paid screens = 50 GB).
  - Giới hạn tổng dung lượng 1 Playlist: **2 GB** (trên **Free Plan**: tối đa **30 items và 200 MB** mỗi playlist).
- **`Replace Asset`:** Chỉ dùng được cho **file upload trực tiếp** (ảnh/video/tài liệu), **KHÔNG** dùng cho Apps; file mới **bắt buộc cùng media type** (ảnh thay ảnh, video thay video); tự cập nhật toàn bộ Playlist, Schedule, ScreenZones đang dùng.
- **Cách phát PDF:** Nhập thời lượng cho **toàn bộ file PDF** → mỗi trang tự chia đều (vd PDF 10 trang đặt `200s` ⇒ mỗi trang `20s`; tối thiểu `4s/trang` trong Playlist). Nếu PDF quá nặng hoặc lỗi font/render, khuyến nghị xuất sang ảnh.
- **`Live / Expire`:**
  - Có **2 loại**: `One time` (`Live Immediately` hoặc hẹn `Schedule`; `Non Expiring` hoặc `Expire At`; chọn `Timezone`; có checkbox **tự xóa asset sau khi hết hạn**) và `Schedule` (lặp theo lịch).
  - Khi hết hạn: player tự bỏ qua; trong Playlist và Schedule hiện **banner cảnh báo số lượng item đã hết hạn**, bấm vào xem danh sách chi tiết và xóa gọn ngay.
  - Có thể multi-select nhiều asset để cài `Live/Expire` hàng loạt.
- **Share Link trên Files/Assets:** Chỉ **Folder** mới có `Share Link` — **từng Asset đơn lẻ KHÔNG có `Share Link`**.

### 3.2. Playlists *(Rất hay bị hỏi các tính năng nâng cao bạn để ở Phase 2!)*
- **Luật cơ bản:**
  - Thời lượng mặc định khi kéo item mới vào: **20 giây**; tối thiểu **4 giây** (tài liệu tối thiểu **4s × số trang**).
  - Một số loại nội dung **không sửa được duration** (vì tự kiểm soát thời lượng): MRSS feeds, nội dung đồng bộ từ Google Drive/Dropbox/OneDrive, Content Rotation app. Với video, nếu sửa duration sẽ hiện nút **Reset** để đưa về độ dài gốc.
  - **Chỉ tạo được Playlist mới khi đang ở tab `Home`** (nếu đang xem `Shared`, `Favorites`, hoặc `Trash` thì không tạo được).
  - **Default Playlist Settings** (cấp tài khoản): Chỉ **Owner** hoặc **Super Admin** mới chỉnh được.
- **Tùy chọn hiển thị & chuyển cảnh:**
  - **Scale** (cho Image / Video / Document riêng biệt): `None` (kích thước gốc căn giữa), `Fit` (mặc định, giữ tỉ lệ, có thể có viền đen), `Stretch` (kéo đầy khung, có thể méo), `Zoom` (phóng đầy khung, cắt rìa).
  - **Transition:** `Fade, Slide from Right, Slide from Left, Rotate In, Flip, Gallery, None`.
  - **Transition Speed:** `Slow, Medium, Fast, Custom` (thanh trượt `1–20s`).
  - **Playlist Color:** Chọn 1 trong **6 màu** để phân biệt trực quan khi đưa vào Schedule.
- **Các tính năng nâng cao trong SCIO (bạn đẩy sang Phase 2 nhưng PHẢI hiểu rõ cách chạy):**
  1. **Nested Playlists** *(Standard plan+)*: Lồng playlist con (vd *Global*) vào playlist cha (*Regional*). Nếu giới hạn duration của playlist con trong playlist cha: ngắn hơn thì lặp cho đủ, dài hơn thì bị cắt ngang; transition của item trong playlist con vẫn giữ nguyên.
  2. **Sub-playlist Control** *(Pro Plus+)*: Khi nhúng làm sub-playlist, chỉnh được `Rotate X items` (mỗi vòng chỉ phát X item rồi chuyển tiếp, vòng sau chạy tiếp) và `Max duration per item` (trần thời gian mỗi item). *(Lưu ý: Bật `Sync Play` trên Master Playlist sẽ bỏ qua Sub-playlist Control!)*.
  3. **Resume on Next Play** *(Pro Plus+)*: Khi quay lại playlist bị ngắt (hoặc video 5 phút nhưng đặt duration 1 phút), lượt sau phát tiếp từ điểm dừng chứ không chạy lại từ đầu.
  4. **Play Every** *(Pro Plus+)*: Lặp item theo chu kỳ thời gian (vd mỗi 15p / 1h). **Chờ item đang phát chạy xong rồi mới chèn vào**; **chỉ hoạt động ở root playlist** (không hoạt động trong sub-playlist) và vị trí trong danh sách không còn ảnh hưởng.
  5. **Content Tags & Content Tag Rules** *(Pro Plus+)*: Dùng chung 1 Global Playlist cho nhiều màn hình nhưng lọc nội dung theo tag.
     - Tag tự normalize thành chữ thường và thay khoảng trắng bằng gạch ngang (`Front Lobby` → `front-lobby`).
     - Có 3 mức: `Use Asset Default`, `Use Playlist Default`, hoặc `Custom` trên từng item.
     - Trên `Edit Screen → Advanced → Content Tag Rule`: cấu hình luật `Inclusion` / `Exclusion` với `AND` / `OR` và nhiều ruleset.
     - **Gotcha cực đắt:** *Content Tag Rules **KHÔNG** áp dụng trong chế độ Screen Preview trên web (do giới hạn trình duyệt), chỉ có tác dụng khi phát trên thiết bị thật.*
  6. **Item Schedule & Apply To (`All / Play on / Not play on`):** Lên lịch riêng cho từng item trong playlist hoặc giới hạn item chỉ phát / không phát trên một số Screen / Screen Tags.
  7. **Respect Orientation:** `None / Both / Landscape / Portrait`.
  8. **External Share Link** *(Pro Plus+)*: Chia sẻ playlist/folder cho người ngoài không cần tài khoản — cấu hình `General Access` (`Restricted / Account Members / Anyone with the Link`), quyền `Viewer / Editor`, `Notify Email / BCC Myself`, mật khẩu truy cập (`Enable Access Password`), ngày hết hạn (`Enable Expiration`) và `Unshare` để thu hồi.
  9. **Playlist Operation Report & `Used In`:** Tải báo cáo cấu hình hoạt động của playlist; xem danh sách screens, schedules, split screens đang sử dụng playlist đó.

### 3.3. Schedules
- **Quy tắc trùng lịch (Overlap Rules):**
  - Event **1 lần (one-time)** luôn ưu tiên hơn event **lặp (recurring)**. Ví dụ: Recurring A (`9h–17h`) trùng One-time B (`10h–11h`) ⇒ `9h–10h` phát A → `10h–11h` phát B → `11h–17h` tự quay lại A.
  - Hai event **lặp trùng nhau** ⇒ event được **tạo / cập nhật sau cùng** được ưu tiên.
- **Khoảng trống lịch (Empty slots):**
  - Mặc định phát **màn hình đen (black screen)**.
  - Tránh màn hình đen bằng `Default Content` ở 2 cấp: **Account Level** (áp dụng cho các schedule *mới tạo*) và **Schedule Level** (`None / Use Account Default / Asset / Playlist` — luôn ưu tiên hơn cấp Account).
- **Múi giờ & DST:** Mọi thiết bị phát theo **giờ địa phương của thiết bị** (tạo lịch `10h–11h` thì màn hình ở EST chạy 10h EST, màn hình ở PST chạy 10h PST) và tự xử lý Daylight Saving Time.

### 3.4. Screens & Player
- **Pairing & Unpairing:**
  - Mã 6 ký tự **phân biệt chữ hoa/thường** (có checkbox `Use lowercase pairing code` nếu thiết bị hiện chữ thường).
  - Unpair từ Portal: bấm `Remove` và **gõ `DELETE`** (không thể hoàn tác, muốn dùng lại phải pair mã mới).
  - Unpair ngay trên thiết bị: mở side menu (phím `Enter` trên Windows/Mac/Linux hoặc nút Menu 3 gạch trên remote) → `Unpair Device`.
- **Giới hạn thiết bị trên Free Plan:**
  - **Được dùng:** OptiSigns Player / OptiKiosk, Windows, Linux, macOS, Raspberry Pi.
  - **KHÔNG hỗ trợ trên Free Plan:** Amazon Fire TV/FireStick, Android TV/Google TV, Roku, Smart TV (Samsung, LG...), ChromeOS, Apple TV/iOS/iPad, BrightSign.
- **Online / Offline & Mất mạng:**
  - App báo trạng thái về portal mỗi **30 giây**; mất tín hiệu quá **10 phút** → đổi sang **Offline** (do tắt app hoặc rớt mạng).
  - Khi mất mạng: nội dung tải về được (ảnh, video, tài liệu) vẫn phát bình thường từ cache; nội dung live (YouTube, web, social) bị bỏ qua. Mọi thay đổi trên portal lúc thiết bị offline sẽ được cache lại và tự áp dụng khi online trở lại.
- **`Push to Screens` (2 cách gán nội dung):**
  - Cách 1: `Screens → Edit` (1 hoặc nhiều màn hình).
  - Cách 2: Nút `Push to Screens` (từ Assets, Playlists, Schedules, Designer, Split Screen):
    - Chọn **khi nào**: `Push Now`, `Schedule Changes` (hẹn giờ Go-Live + Expiration, có thể hủy trên trang Screens), `Temp Takeover` (chiếm màn hình tạm rồi tự quay lại nội dung cũ).
    - Chọn **đích đến**: `Screens`, `Tags`, `Tag Rules`.
    - **Gotcha cực hay:** Khi Push 1 **Asset** tới màn hình **đang chạy sẵn một Playlist**, SCIO hiện lựa chọn: *(1) Thêm asset vào cuối playlist đang chạy (kèm duration)* HOẶC *(2) Ghi đè gán thẳng asset lên màn hình*.
- **`Edit Screen` (nhớ các nhóm chính):**
  - **Cơ bản:** Device Name (không hiện trên TV), Tags, Type (`Asset / Playlist / Schedule / Stop Playing`), Scale, Orientation (`Landscape / 90° / 180° / 270°` — xoay được từ portal hoặc trên app).
  - **Advanced:** Location & Functional Location, `Show Downloading Status`, `Show Offline Indicator`, `Background Type` (`Default / Color / Image / Transparent`), `Sync Play`, `Preload Assets in Playlist` (nên tắt nếu có web động/animation), `Preload Playlist`, `Content Tag Rule`, `Mute`.
  - **More:** `Lock Down` (kiosk ẩn menu/khóa thoát app), `Playback Control` (cho phép next/prev/pause), `Proof of Play`, Brightness, Volume, Operational Schedule (HDMI-CEC / RS-232 tắt mở TV), `Polling Interval`, `Heartbeat Interval`, Remote Control, AI/Sensor Add-On, External COM.
  - **Thanh dưới cùng:** `Preview` (xem trước *chưa cần lưu*), `Identify Screen` (hiện tên thiết bị & info lên màn hình trong **30 giây**), `Device Info` (nút `i`), `Device Additional Attributes` (nút cờ lê — truyền biến cho Power BI / API filter).
- **`Sync Play`:** Đồng bộ phát cùng thời điểm giữa nhiều màn hình (không cần cùng LAN nhưng phải cùng múi giờ và đồng bộ đồng hồ qua 1 thiết bị làm `Server` hoặc `Google NTP`). Khi bật Sync Play, playlist có thể không bắt đầu từ item đầu tiên và **Sub-playlist Control / Advanced Playback Controls sẽ bị vô hiệu hóa**.

---

## 4. TRỌNG TÂM 3: Review Code Bài Home Test (OptiBot Mini-Clone)

Hãy nắm chắc từng module trong repo để giải thích rành mạch khi interviewer mở code trên laptop của bạn:

### 4.1. Luồng xử lý & Điểm cộng trong code hiện tại
- **[scraper.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/scraper.py)**
  - Gọi **Zendesk Help Center API v2** (`per_page=100`, lặp qua `next_page`) thay vì cào HTML trang web thuần → sạch, ổn định, nhanh (cào trọn bộ **396 bài** thay vì tối thiểu 30 bài).
  - Bỏ qua `draft` và bài `body` rỗng; có `_get_with_retry` xử lý HTTP `429` theo header `Retry-After`.
  - Làm sạch HTML nhiều lớp trong `strip_html_noise`: xóa comment, tag rác (`STRIP_TAGS`), ARIA `NOISE_ROLES`, regex `NOISE_ATTR_RE` (`nav/sidebar/ads/votes/comments...`), unwrap `span/font`, xóa `<p>`/`<a>` rỗng.
  - Custom `ArticleConverter(MarkdownConverter)`: giữ language của code block + tự nới dài fence nếu code có ```` ``` ````; giữ link + title; chuyển `<iframe>` (YouTube/Canva) thành `[title](src)` để chatbot giữ lại link video hướng dẫn.
  - `render_article`: gắn YAML frontmatter (`id, title, url, section_id, updated_at, labels`) và dòng `Article URL: ...` ngay đầu bài → giúp OpenAI Assistant trích dẫn chuẩn xác format `"Article URL:"` theo yêu cầu system prompt.
  - Chống trùng slug bằng hậu tố `-<article_id>`.
- **[uploader.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/uploader.py)**
  - **Chiến lược Chunking:** `static` (`max_chunk_size_tokens = 600`, `chunk_overlap_tokens = 120`, overlap 20%) thay cho `auto` (`800/400`) để mỗi chunk gói gọn 1–2 bước hướng dẫn, truy hồi chính xác hơn; dùng `tiktoken` (`cl100k_base`) tính và log `uploaded_chunks` / `total_chunks` (396 files ≈ 1.492 chunks).
  - **Stateless Delta Sync:** Lưu `{"filename", "sha256"}` trực tiếp trong `attributes` của OpenAI Vector Store file → **không cần DB hay state file bên ngoài**, cực gọn cho container chạy xong thoát và GitHub Actions.
  - **Cập nhật an toàn (`to_update`):** `_upload_file` xong (`status == "completed"`) rồi mới `_delete_old_file` → tránh mất bài nếu upload thất bại giữa chừng; có thêm nhánh `to_backfill` để gắn hash cho file cũ chưa có attribute mà không tốn tiền embed lại.
  - Tăng tốc song song bằng `ThreadPoolExecutor(max_workers=8)`.
- **[main.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/main.py), [Dockerfile](file:///home/hanbiro/Desktop/Workspace/AI-assistant/Dockerfile) & [daily-sync.yml](file:///home/hanbiro/Desktop/Workspace/AI-assistant/.github/workflows/daily-sync.yml)**
  - Docker tối ưu layer cache (`COPY pyproject.toml uv.lock` + `uv sync --frozen --no-dev --no-install-project` trước khi copy code); hỗ trợ cả `API_KEY` lẫn `OPENAI_API_KEY` (`docker run --rm -e API_KEY=... optibot-sync main.py` chạy 1 lần rồi exit 0).
  - GitHub Actions chạy cron `0 2 * * *` (02:00 UTC = 09:00 giờ VN) + `workflow_dispatch`, lưu `sync.log` thành artifact 30 ngày.

### 4.2. Điểm hạn chế / Trade-offs & Cách nâng cấp lên Production *(Rất hay bị hỏi!)*

| Câu hỏi interviewer có thể hỏi | Hiện trạng trong code | Cách bạn trả lời & phương án nâng cấp |
| :--- | :--- | :--- |
| **Bài viết bị xóa hoặc ẩn về `draft` trên Zendesk thì sao?** | `sync_directory` chỉ xử lý `added / updated / skipped`, **chưa xóa** file cũ trên Vector Store. | So sánh `remote.keys() - local_filenames` để xóa các file không còn tồn tại (kèm ngưỡng an toàn, vd không xóa hàng loạt nếu số bài cào về tụt bất thường do lỗi mạng). |
| **Nếu OptiSigns đổi tiêu đề bài viết (đổi URL slug)?** | Key đối chiếu đang là `filename` (`<slug>.md`), đổi slug sẽ tạo file mới và để sót file cũ. | Dùng `article_id` làm key trong `attributes` (hoặc đặt tên file `<id>-<slug>.md`) để đổi tiêu đề vẫn nhận diện đúng là `updated`. |
| **Một file bị lỗi mạng / dính OpenAI 429 giữa lúc chạy `ThreadPoolExecutor`?** | `pool.map` sẽ ném exception làm dừng job; `_upload_file` chưa có exponential backoff retry. | Dùng `as_completed` để xử lý độc lập từng file, thêm retry backoff cho 429/5xx, log danh sách file lỗi cuối job và exit non-zero để CI cảnh báo. |
| **Nếu Knowledge Base tăng từ 396 lên 20.000 bài?** | Re-scrape full mỗi ngày; `updated_at` nằm trong frontmatter nên dù nội dung body không đổi, nếu Zendesk touch `updated_at` thì SHA-256 vẫn đổi. | Dùng Zendesk Incremental Export (`start_time`) + hash tách riêng `title + body` (không phụ thuộc timestamp nếu không cần), hoặc lưu checkpoint vào object storage/DB. |
| **Chưa có unit test (+5 điểm bonus) & đánh giá chất lượng RAG?** | Chưa viết test tự động. | Nêu rõ bộ test sẽ thêm: `pytest` test `strip_html_noise`, `html_to_markdown` (code fence, iframe, links), `count_tokens_and_chunks`, mock OpenAI client test 4 nhánh `add / update / skip / delete`, và bộ golden Q&A eval kiểm tra độ chính xác câu trả lời + citation URL. |
| **Chính xác `tiktoken` vs OpenAI chunker?** | `count_tokens_and_chunks` dùng `cl100k_base` ước lượng theo sliding window; OpenAI `file_search` có thể tách biên nhẹ khác đi (câu/đoạn) hoặc dùng `o200k_base`. | Thừa nhận đây là ước lượng deterministic phía client vì OpenAI Vector Store File API không trả về số chunk trực tiếp trong response; giải thích rõ ưu/nhược điểm. |

---

## 5. TRỌNG TÂM 4: Kinh nghiệm Làm việc, Dự án Quá khứ & Kỹ năng Fullstack

HR nhắn rõ bạn sẽ trao đổi thêm về **những công việc và dự án từng tham gia trước đây**. Với level **Mid / Senior Fullstack**, hãy chuẩn bị sẵn **2–3 dự án tâm đắc nhất** theo khung sau (mỗi dự án nói gọn trong 2–3 phút, sẵn sàng đi sâu khi bị hỏi):

1. **Bối cảnh & Quy mô:** Bài toán kinh doanh là gì? Bao nhiêu user/request/thiết bị? Team bao nhiêu người và vai trò cụ thể của bạn (ownership phần nào)?
2. **Kiến trúc & Quyết định kỹ thuật (Trade-offs):**
   - Tại sao chọn stack/database/kiến trúc đó thay vì phương án khác?
   - Có những điểm nào sau này nhìn lại bạn muốn làm khác đi?
3. **1–2 bài toán khó / Sự cố Production đáng nhớ:**
   - Gắn với các chủ đề rất gần với OptiSigns: **realtime/WebSocket/polling**, **upload & xử lý file lớn bất đồng bộ (queue/worker)**, **cache invalidation / CDN**, **tối ưu hiệu năng DB/FE (render danh sách lớn, drag-and-drop, state phức tạp)**, hoặc **memory leak / ổn định chạy dài hạn**.
   - Trình bày theo mạch: *Triệu chứng → Cách khoanh vùng/debug (metrics, logs, profiler) → Giải pháp gốc → Kết quả đo được*.

### Câu hỏi hay nên chuẩn bị để hỏi ngược lại Interviewer (chọn 2–3 câu)
- *"Trong bản Planning Brief A em chọn REST + PostgreSQL + Electron cho Phase 1; không biết kiến trúc SCIO thực tế hiện nay của team xử lý bài toán đồng bộ manifest và offline cho nhiều nền tảng player (Android/Fire TV/Windows/Smart TV) khác như thế nào?"*
- *"Với quy mô hàng trăm nghìn màn hình đang kết nối của OptiSigns, bài toán kỹ thuật nào đang là thách thức thú vị nhất của team Fullstack tại văn phòng HCM trong 6–12 tháng tới?"*
- *"Team tổ chức quy trình test hồi quy và kiểm thử thực tế trên thiết bị player (nhất là các edge case offline / memory leak) như thế nào trước mỗi đợt release?"*

---

## 6. Kế hoạch Ôn tập Gọn cho Chiều & Tối Nay (07/12)

| Khung giờ | Việc cần làm | Thời lượng |
| :--- | :--- | :---: |
| **Chiều nay (Phiên 1)** | Dọn API key trong [AIAssistant_demo](file:///home/hanbiro/Desktop/Workspace/AI-assistant/AIAssistant_demo), mở `app.optisigns.com` bấm lại 1 lượt toàn bộ Assets, Playlists (kể cả Advanced/Nested/Tags/Share), Schedules (Overlap/Default Content) và Edit Screen (Basic/Advanced/More/Push) — đặc biệt kiểm tra Trash trên Files/Assets. | 45–60 phút |
| **Chiều nay (Phiên 2)** | Đọc kỹ lại [SCIO-Brief-A-Plan.vi.md](file:///home/hanbiro/Desktop/Workspace/AI-assistant/SCIO-Brief-A-Plan.vi.md) và tập tự trả lời thành tiếng 7 câu phản biện ở Mục 2.2 (đặc biệt: cắt scope khi thiếu thời gian/người, lý do thứ tự M0→M5, xử lý quota, Replace Asset, Thundering Herd). | 45 phút |
| **Tối nay (Phiên 3)** | Đọc lướt lại [scraper.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/scraper.py), [uploader.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/uploader.py), [main.py](file:///home/hanbiro/Desktop/Workspace/AI-assistant/main.py), [Dockerfile](file:///home/hanbiro/Desktop/Workspace/AI-assistant/Dockerfile) và nắm 6 điểm cải tiến production ở Mục 4.2. | 30 phút |
| **Tối nay (Phiên 4)** | Chốt dàn ý 2–3 dự án cũ (STAR + 1 sự cố khó + kiến trúc) và test sẵn laptop (pin, Docker, mở tab sẵn). Đi ngủ sớm giữ tinh thần tỉnh táo cho 10:00 AM sáng mai! | 30–45 phút |
