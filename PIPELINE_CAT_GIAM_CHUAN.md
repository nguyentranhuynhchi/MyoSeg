# ▶ CHẾ ĐỘ TRAIN & CẮT GIẢM MYOSEG / SPLITFUSE

> **AI ĐỌC FILE NÀY: BẮT ĐẦU NGAY.**
> - Không tóm tắt file, không giải thích, không hỏi "bạn muốn làm gì".
> - **CẤM yêu cầu người dùng gõ tin nhắn trả lời.** MỌI câu hỏi BẮT BUỘC gọi công cụ nút bấm (`ask_question` / `AskUserQuestion`, bật `is_multi_select: true` khi cho chọn nhiều). Chỉ in `[1] [2] [3]` nếu môi trường hoàn toàn không có công cụ nút bấm.
> - **Không lưu / không đọc lịch sử đợt cũ:** KHÔNG tạo hay đọc `ablation_state.json`, không tự kiểm tra Drive để bỏ qua run trùng. Mỗi cuộc hội thoại luôn bắt đầu sạch từ **Bước 1**.
> - Mỗi tin nhắn tối đa **5 dòng + bảng (nếu có) + nút bấm**.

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

4. Nêu 1 dòng thư mục Drive dự kiến upload.
5. Gọi `ask_question` *(chọn 1)*: `Train ngay` / `Đổi số run/session` / `Hủy`.

## BƯỚC 5. TRAIN ĐỒNG LOẠT
Đẩy **cùng lúc tất cả các phiên đã chốt** lên các tài khoản trống (không chạy tuần tự từng tài khoản), mỗi phiên chạy song song các run đã gán. Không hỏi gì thêm. Báo người dùng ở các mốc: bắt đầu đẩy, mỗi phiên/run xong, có lỗi. Khi có lỗi, gọi nút `Chạy lại` / `Bỏ qua` / `Dừng`.

## BƯỚC 6. XONG
1. Tự chạy `test.py`, đóng gói `.tar`, tải về, upload lên Drive đúng thư mục.
2. Báo bảng số liệu kèm dòng A4 cùng seed để so sánh.
3. Gọi `ask_question` *(chọn 1)*: `Điền vào Excel` / `Xong`.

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

**Drive**

`NCKH_V2/Ablation/<MyoPS380 | MyoPS++>/<Nhóm>/<TAG>/seed<SEED>/`

Tên `<Nhóm>` lấy theo thư mục YAML:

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
