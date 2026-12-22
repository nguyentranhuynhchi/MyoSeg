# ▶ CHẾ ĐỘ TRAIN & CẮT GIẢM MYOSEG / SPLITFUSE

> **AI ĐỌC FILE NÀY: BẮT ĐẦU NGAY.**
> - Không tóm tắt file, không giải thích, không hỏi "bạn muốn làm gì".
> - **LUÔN kết thúc mọi điểm chờ người dùng bằng tool nút bấm (`ask_question` / `AskUserQuestion`) ngay trong cùng lượt in bảng.** TUYỆT ĐỐI KHÔNG kết thúc lượt chỉ bằng văn bản khi đang chờ người dùng chọn hoặc xác nhận (kể cả câu xác nhận `Train ngay`). Bật `is_multi_select: true` khi cho chọn nhiều. Chỉ in `[1] [2] [3]` nếu môi trường không có tool nút bấm.
> - **Không lưu / không đọc lịch sử đợt cũ:** KHÔNG tạo hay đọc `ablation_state.json`, không tự kiểm tra Drive để bỏ qua run trùng. Mỗi cuộc hội thoại luôn bắt đầu sạch từ **Bước 1**.
> - Mỗi tin nhắn tối đa **5 dòng + bảng/cây thư mục (nếu có) + nút bấm**.

---

## BƯỚC 1. CHỌN LOẠI CHẠY, TẬP DỮ LIỆU & SEED (1 lần gọi nút bấm gồm 3 câu hỏi)
Câu trả lời đầu tiên của AI **gọi ngay `ask_question` với 3 câu hỏi nút bấm**:

1. **Loại chạy** *(chọn 1)*:
   - `Cắt giảm Ý tưởng & Attention (Idea: N1–N3)`
   - `Cắt giảm Kiến trúc (Arch: C01–C07, A0–A3)`
   - `Cắt giảm Loss (Loss: L0–L14)`
   - `Cắt giảm Modality (Modality: M1–M6)`
   - `Train Full A4 (SplitFuse gốc)`
2. **Tập dữ liệu** *(chọn 1)*:
   - `Cả 2 tập (MyoPS380 + MyoPS++)`
   - `Chỉ MyoPS380`
   - `Chỉ MyoPS++`
3. **Seed** *(chọn nhiều — `is_multi_select: true`)*:
   - `Cả 5 seed chuẩn (1234, 1098, 1024, 2026, 6868)`
   - `1234`
   - `1098`
   - `1024`
   - `2026`
   - `6868`

*(Muốn nhập tùy chọn ngoài danh sách, người dùng tự bấm `Other` sẵn có trên giao diện nút.)*

## BƯỚC 2. CHỌN MÃ BIẾN THỂ CỤ THỂ (1 lần gọi nút bấm — `is_multi_select: true`)
Lấy repo `https://github.com/nguyentranhuynhchi/MyoSeg.git`, nhánh `main`, commit mới nhất:
- Nếu Bước 1 chọn **`Train Full A4`** → dùng `training/config/splitfuse.yaml`, **bỏ qua Bước 2**, sang thẳng Bước 3.
- Nếu chọn 1 nhóm cắt giảm → đọc toàn bộ `*.yaml` trong thư mục nhóm tương ứng và **gọi `ask_question` (`is_multi_select: true`)** hiện nút chọn mã:
  - `ablation_idea`: `Tất cả N1–N3` | `N1_No_Idea1 (− Ý tưởng 1)` | `N2_No_Idea2 (− Ý tưởng 2)` | `N3_No_Attention (− Attention SSPA+AG)`
  - `ablation_arch`: `Tất cả C01–C07 (Factorial)` | `C01`..`C07` | `A0`..`A3` *(tách 2 câu hỏi multi-select: `C01–C07` và `A0–A3` trong cùng 1 lần gọi)*
  - `ablation_loss`: tách 2 câu hỏi multi-select trong cùng 1 lần gọi (`L0–L8` và `L9–L14`, kèm mô tả ngắn từ dòng đầu YAML)
  - `ablation_modality`: `Tất cả M1–M6` | `M1 (−CINE)` | `M2 (−PSIR)` | `M3 (−T2w)` | `M4 (CINE only)` | `M5 (PSIR only)` | `M6 (T2w only)`
- Nếu người dùng chọn `Other` (mô tả cắt giảm mới chưa có YAML) → báo rõ phần code cần thêm + gọi nút `Dừng` / `Thiết kế code mới`.

## BƯỚC 3. KIỂM NHANH (tự làm ngầm, không hỏi)
1. **YAML dựng được mô hình:** Kiểm tra trên CPU vài giây, ghi số tham số từng biến thể (A4 = `22,830,666`). Lỗi thì dừng báo lỗi.
2. **Quét toàn bộ tài nguyên:** Gọi `session-hub` (`sync_accounts`, `list_sessions`) lấy đủ danh sách tài khoản, loại GPU + VRAM (GB), số phiên (slot) đang trống, và quota (giờ Kaggle) / CU (Colab) còn lại.

**Không kiểm dữ liệu Kaggle. Không kiểm lịch sử đã train trên Drive. Không đo máy thử 3 epoch.**

## BƯỚC 4. BÁO TÀI NGUYÊN → PHÂN BỔ KẾ HOẠCH (1 nút bấm)
1. In bảng tài nguyên hiện có:

| Tài khoản | GPU (VRAM) | Slot trống | Quota / CU còn lại |
|---|---|---|---|

2. **Quy tắc phân bổ mặc định:** Chạy **2 run song song / 1 session** trên RTX Pro 6000 (96 GB). Dùng đồng loạt **tất cả tài khoản và slot đang trống** để đẩy chạy song song tối đa.
3. In bảng phân bổ cụ thể từng tài khoản → phiên → đúng run (biến thể × tập × seed):

| Tài khoản | Phiên (Session) | Các run chạy song song trong phiên |
|---|---|---|

4. Nêu 1 dòng thư mục Local & Drive dự kiến (cấu trúc chi tiết sẽ soi Drive thật để chốt ở Bước 6 trước khi lưu/upload).
5. **BẮT BUỘC gọi `ask_question` ngay trong chính lượt này** (không kết thúc lượt khi chưa gọi `ask_question`), chọn 1 nút: `(Recommended) Train ngay theo kế hoạch` / `Đổi số run/session` / `Đổi tài khoản hoặc GPU` / `Hủy`.

## BƯỚC 5. TRAIN ĐỒNG LOẠT & TỰ ĐỘNG CANH GÁC
1. Đẩy **cùng lúc tất cả các phiên Đợt 1** lên các tài khoản/slot trống (không chạy tuần tự từng tài khoản), mỗi phiên chạy song song các run đã gán.
2. **Ngay sau khi đẩy xong, BẮT BUỘC gọi `schedule` hẹn giờ tự canh định kỳ mỗi 10 phút** (không dùng `sleep` trong shell, không dừng im lặng).
3. Mỗi lần thức dậy kiểm tra (`list_jobs`, `get_job_logs`):
   - Phiên nào xong → tự tải output (`.tar`) về thư mục tạm local, báo ngắn 1 bảng tiến độ, và nếu còn run Đợt sau thì **tự đẩy ngay vào slot vừa trống**, rồi đặt `schedule` tiếp cho đến khi hoàn tất 100%. *(Chưa upload thẳng file `.tar` thô lên Drive — mọi bước giải nén, cập nhật tổng hợp và đồng bộ thực hiện theo chuẩn Bước 6.)*
   - Nếu gặp lỗi hoặc kẹt hàng đợi > 30 phút → báo rõ nguyên nhân và **gọi `ask_question`**: `Chờ tiếp` / `Chạy lại` / `Chuyển sang L4 x4` / `Bỏ qua` / `Dừng`.

## BƯỚC 6. LƯU TRỮ ĐỒNG BỘ LOCAL ↔ DRIVE, CẬP NHẬT TỔNG HỢP & BÁO CÁO

> **Nguyên tắc sống còn:**
> - File `.tar`/`.zip` **chỉ dùng để tải từ Kaggle về**. Khi báo **XONG**, cả **Local** và **Drive** BẮT BUỘC đã **giải nén hoàn chỉnh** (KHÔNG để `.tar` sống) và có **cấu trúc thư mục, file, bảng tổng hợp GIỐNG NHAU 100%**.
> - **Luôn dựng trọn bộ ở Local trước rồi mới đồng bộ lên Drive** (nếu Drive lỗi/rate-limit, người dùng chỉ cần tự up đúng 1 thư mục Local đó là toàn vẹn).
> - **Không hardcode cứng cây thư mục:** Cây ở Phụ lục chỉ là *kiến trúc đề xuất để tham khảo* (phù hợp cho cắt giảm; với train bình thường hoặc thí nghiệm loại khác có thể khác). Luôn soi Drive thật trước rồi mới chốt.

### 6.1. Soi cặn kẽ Drive thật → Show 2 cây → Chờ duyệt bằng nút bấm
1. Lên Drive kiểm tra **cặn kẽ (không làm qua loa)** thư mục đích và/hoặc thư mục anh em cùng loại với nội dung vừa chạy:
   - Soi đủ các tầng: cấp nhóm (có `summaries/` và các file tổng hợp nào?), cấp biến thể (có `.yaml`, `seeds_summary.csv` đặt ở đâu?), tận bên trong từng `seed*/` (đã giải nén thành thư mục gì, gồm những file nào?), và **đọc trực tiếp header/format thực tế** của file `.csv`/`.md` mẫu trên Drive.
   - Nếu là loại thí nghiệm mới chưa có thư mục tương đương trên Drive → soi thư mục cha gần nhất để giữ đúng quy ước chung của nhóm.
2. In rõ 2 cây lên giao diện:
   - **Cây 1:** Cấu trúc thật nhóm đang lưu trên Drive (kèm đường dẫn cụ thể).
   - **Cây 2:** Cấu trúc đề xuất sẽ dựng **đồng bộ 100%** ở cả **Local** và **Drive** (ghi rõ đường dẫn gốc Local & Drive).
3. **BẮT BUỘC gọi `ask_question` ngay trong chính lượt này**, chọn 1 nút:
   - `(Recommended) Đồng ý — dựng đồng bộ 100% ở cả Local & Drive`
   - `Chỉ dựng hoàn chỉnh ở Local (để tôi tự up lên Drive)`
   - `Sửa lại cấu trúc hoặc đường dẫn (nhập ở Other)`

### 6.2. Giải nén Local → Bổ sung tăng dần & Cập nhật thông tin chung (toàn vẹn) → Đồng bộ Drive
1. **Dựng/bổ sung vào thư mục Local đã duyệt:**
   - Giải nén toàn bộ `.tar` vừa tải vào đúng cây đã duyệt (đảm bảo đã chạy `test.py` trên `test_vol` và đủ `checkpoints/`, `logs_.../`, `test_results/`).
   - **Bổ sung tăng dần giữa nhiều cuộc hội thoại độc lập:** Khi thêm seed hoặc biến thể mới vào đường dẫn đã có dữ liệu trước đó (ở Local hoặc trên Drive), **TUYỆT ĐỐI KHÔNG xóa hoặc ghi đè mất các seed/biến thể cũ**. Nếu trên Drive đã có các seed cũ chưa có ở Local (hoặc còn dạng `.tar`), báo rõ và đồng bộ/đọc đủ `metrics.json` của **tất cả các seed hiện có (cũ + mới)**.
2. **Cập nhật toàn bộ thông tin chung (bắt buộc giữ tính toàn vẹn):**
   - Tính lại và cập nhật **mọi file tổng hợp chung** bị ảnh hưởng dựa trên **TOÀN BỘ các seed/biến thể hiện có (cũ + mới)** theo đúng tên cột, số chữ số thập phân và dòng `Summary` đã soi ở Bước 6.1 (ví dụ: `<TAG>/seeds_summary.csv`, `summaries/<TAG>/seeds_summary.csv`, `summaries/<nhom>_summary.{csv,md}`…).
   - Tuyệt đối không để file tổng hợp chỉ chứa riêng các seed của phiên vừa chạy hoặc giữ nguyên số liệu cũ lỗi thời.
3. **Đồng bộ sang Drive (nếu được chọn):**
   - Upload toàn bộ thư mục/file mới và **update (ghi đè đúng bản mới)** cho tất cả các file tổng hợp chung đã thay đổi.
   - Tự thử lại (retry backoff) khi gặp giới hạn tốc độ (`403/429`). Nếu lỗi không thể upload tiếp, **dọn sạch thư mục rỗng lỡ tạo** trên Drive và báo rõ để người dùng tự up từ thư mục Local đã hoàn chỉnh.

### 6.3. Báo cáo số liệu & Minh bạch danh sách đã thêm / đã sửa
1. Báo bảng số liệu kèm dòng A4 đối chiếu (cùng seed nếu 1 seed; `Mean ± SD` nếu ≥ 2 seed; ghi rõ commit, GPU, phiên bản torch).
2. **BẮT BUỘC in bảng/danh sách minh bạch tính toàn vẹn:**
   - **Đường dẫn Local & Drive đã thêm mới** (liệt kê chính xác từng thư mục `seed*/`, biến thể…).
   - **Các thư mục & file thông tin chung đã cập nhật lại** (ghi rõ thay đổi cụ thể, ví dụ `seeds_summary.csv: cập nhật từ n=1 → n=5`, `summaries/idea_ablation_summary.{csv,md}: cập nhật N1–N3`).
   - **Mục chưa cập nhật / lỗi (nếu có):** nói thẳng, tuyệt đối không giấu.
3. **BẮT BUỘC gọi `ask_question` ngay trong lượt này**, chọn 1 nút: `(Recommended) Điền / cập nhật vào Excel` / `Chạy thêm đợt khác` / `Xong`.

---

## PHỤ LỤC: THÔNG SỐ CỐ ĐỊNH (AI dùng, không hỏi, không đổi)

**Máy và dữ liệu**
- `session-hub`, máy `RtxPro6000`, `enable_internet=false`.
- Đẩy code trực tiếp bằng tham số `repo_path` + `script_path` của MCP `run_on_session` (hoặc CLI `session-hub run <script.py> --repo <thư_mục_MyoSeg> -d nguyntrnhunhch/myoseg-full-data --no-internet --gpu RtxPro6000`). `session-hub` tự đóng gói repo hiện tại, giải nén vào `SESSION_HUB_REPO_DIR` (`/kaggle/working/_repo`), thêm vào `sys.path` và `chdir` vào đó trước khi chạy. Không tự viết mã base64 đóng gói tay, không `git clone`, `pip install` hay upload Drive từ trong kernel.
- Dữ liệu: `dataset_sources=["nguyntrnhunhch/myoseg-full-data"]`
  - `MyoPS380/Processed_data`: copy sang `/tmp`
  - `MyoPSpp_UNet2D_ROI128_1mm.pkg`: giải nén bằng `zipfile`, rồi chạy `python3 -m preprocessing.myopspp_roi --src-path <thư mục giải nén> --dst-path /tmp/myopspp_cache`
  - `R50-ViT-B_16.npz`

**Lệnh train (giống A4; chỉ đổi `--config`, `--seed`, `--run-id`)**
```sh
OMP_NUM_THREADS=1 python3 train.py --base-config training/config/splitfuse.yaml --config <YAML> \
  --dataset <DS> --data-root <DATA> --list-dir <LIST> --label-order <LO> \
  --pretrained <R50> --run-root /tmp/out/<DS> --run-id SplitFuse_<TAG>_seed<SEED> \
  --seed <SEED> --epochs 300 --batch-size 16 --accum-steps 1 --img-size 128 \
  --no-val --amp bf16 --deterministic --num-workers 2 --cpu-threads 1 --no-tensorboard
```
| | `<DS>` | `<LO>` | `<DATA>` | `<LIST>` |
|---|---|---|---|---|
| MyoPS380 | `myops380` | `legacy` | `/tmp/myops380` | `preprocessing/splits/myops380_no_val` |
| MyoPS++ | `myopspp_unet2d_roi128_1mm` | `canonical` | `/tmp/myopspp_cache` | `/tmp/myopspp_cache/lists` |

- `num_workers` **luôn = 2**, kể cả khi chạy song song.
- Nếu session bị cắt: chạy lại với `--resume`, bỏ `--pretrained`.

**Test và output**
- Chạy `test.py --checkpoint <ckpt> --dataset <DS> --data-root <DATA> --split test_vol`.
- Mỗi run đóng gói thành `/kaggle/working/<DS>_<TAG>_seed<SEED>.tar`.

**Kiến trúc lưu trữ ĐỀ XUẤT (chỉ để tham khảo — luôn soi Drive thật ở Bước 6.1 trước khi chốt)**

> ⚠️ Cây dưới đây là chuẩn nhóm hiện đang dùng cho các đợt **Cắt giảm (`Architecture_Ablation`, `Loss_Ablation`)**. Với train bình thường hoặc thí nghiệm loại khác, **chỉ tham khảo nguyên tắc đồng bộ Local ↔ Drive & giải nén sạch**, còn bố cục cụ thể luôn lấy theo kết quả soi Drive thật và xác nhận của người dùng ở Bước 6.1.

Đường dẫn Drive tham khảo cho cắt giảm:
`NCKH_V2/Ablation/<MyoPS380 | MyoPS++>/<Nhóm>/`

Cấu trúc cây chuẩn (áp dụng **giống nhau 100% ở cả Local và Drive**, đã giải nén sẵn, **KHÔNG để file `.tar`**):
```text
<Nhóm>/                                      # ví dụ: Idea_Ablation/
├── summaries/
│   ├── <nhom>_summary.csv                   # Tổng hợp Mean ± SD trên toàn bộ biến thể & seed hiện có
│   ├── <nhom>_summary.md                    # Bản tóm tắt markdown tương ứng
│   └── <TAG>/                               # Bản sao <cfg>.yaml + seeds_summary.csv của từng <TAG>
├── <TAG>/                                   # ví dụ: N1_No_Idea1/
│   ├── <cfg>.yaml                           # Đặt ở cấp biến thể, KHÔNG đặt trong seed*/
│   ├── seeds_summary.csv                    # 11 cột chuẩn (4 chữ số thập phân) + dòng Summary (n=...)
│   └── seed<SEED>/                          # Đã giải nén hoàn chỉnh từ .tar
│       ├── checkpoints/
│       │   └── splitfuse_seed<SEED>.pt
│       └── logs_SplitFuse_seed<SEED>/
│           ├── config.json, metrics.csv, metrics.jsonl, summary.json, train.log
│           ├── splits/                      # train.txt, test_vol.txt
│           └── test_results/                # metrics.json, per_case.csv, test.log, *_pred.npz (+ .nii.gz nếu có)
└── ...
```

11 cột chuẩn của `seeds_summary.csv` *(với `<u>` = `voxel` cho MyoPS380, `mm` cho MyoPS++; luôn đối chiếu lại với file mẫu trên Drive ở Bước 6.1)*:
`seed, scar_dice_pct, scar_hd95_<u>, edema_incl_dice_pct, edema_incl_hd95_<u>, myocardium_ring_dice_pct, myocardium_ring_hd95_<u>, avg_pathology_incl_dice_pct, avg_pathology_incl_hd95_<u>, edema_excl_dice_pct, edema_excl_hd95_<u>`

Ánh xạ tên `<Nhóm>` tham khảo theo thư mục YAML:

| Thư mục YAML | `<Nhóm>` |
|---|---|
| `ablation_arch` | `Architecture_Ablation` |
| `ablation_loss` | `Loss_Ablation` |
| `ablation_modality` | `Modality_Ablation` |
| `ablation_idea` | `Idea_Ablation` |
| `splitfuse.yaml` (Full A4) | `Architecture_Ablation` (`TAG = A4_Full_SplitFuse`) |

**Bảng số liệu**
- Theo mẫu Excel của nhóm. HD95: MyoPS++ tính bằng mm, MyoPS380 tính bằng voxel.
- 1 seed: ghi `XX.XX`. Nhiều seed: ghi `Mean ± SD` (SD mẫu).
- Ghi lại commit, GPU, phiên bản torch.
