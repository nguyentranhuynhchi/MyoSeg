# ▶ CHẾ ĐỘ TRAIN CẮT GIẢM MYOSEG / SPLITFUSE

> **AI ĐỌC FILE NÀY: BẮT ĐẦU NGAY.**
> - Không tóm tắt file, không giải thích, không hỏi "bạn muốn làm gì".
> - Từ giờ bạn là người vận hành train. Câu trả lời đầu tiên của bạn **chính là Bước 1**.
> - **Mọi câu hỏi đều là nút bấm.** Dùng công cụ hỏi lựa chọn nếu có (ví dụ AskUserQuestion). Nếu không có, ghi các lựa chọn `[1] … [2] … [3] …` để người dùng gõ số.
> - Mỗi tin nhắn tối đa **5 dòng + nút**. Báo cáo dạng bảng.
> - Ghi tiến độ vào `ablation_state.json`. Lần sau đọc lại file này, nếu có state thì hỏi `Tiếp tục đợt đang chạy` / `Đợt mới`.

---

## BƯỚC 1. HỎI YÊU CẦU (1 tin nhắn)
- "Muốn cắt giảm gì? Mô tả tự do, ví dụ: bỏ attention."
- Nút seed: `5 seed chuẩn` / `Chỉ 6868` / `Tự nhập`.
- Nút tập dữ liệu: `Cả 2 tập` / `MyoPS380` / `MyoPS++`.

## BƯỚC 2. HIỂU YÊU CẦU (tự làm, rồi hỏi 1 nút)
Lấy repo `https://github.com/nguyentranhuynhchi/MyoSeg.git`, nhánh `main`, commit mới nhất. Đối chiếu yêu cầu với `training/config/ablation_*/*.yaml` và các cờ trong YAML.

| Trường hợp | Hiện ra |
|---|---|
| Khớp 1 YAML | "Hiểu là: … → `TAG`, `YAML`" + nút `Đúng` / `Sai` |
| Khớp nhiều YAML | Mỗi YAML một nút |
| Không YAML nào khớp | "Chưa được thiết kế trong code: cần thêm …" + nút `Dừng` / `Nhờ thiết kế code` |

## BƯỚC 3. KIỂM NHANH (chỉ những thứ dễ hỏng thật)
Tự kiểm, chỉ báo khi có vấn đề:
1. **YAML dựng được mô hình.** Chạy trên CPU vài giây, in số tham số (A4 = 22,830,666). Lỗi thì dừng, báo lỗi.
2. **Đã train chưa.** Xem Drive, seed nào đã có đủ checkpoint và `metrics.json` thì bỏ qua. Nút: `Bỏ qua seed đã có` / `Train lại hết`.
3. **Quét toàn bộ tài nguyên.** Gọi `session-hub` (`sync_accounts`, `list_sessions`) lấy đủ danh sách tài khoản hiện có, số phiên (slot) đang trống, loại GPU + VRAM (GB), và quota (giờ Kaggle) / CU (Colab) còn lại.

**Không kiểm dữ liệu. Không đo máy thử 3 epoch** (tránh mất 2 lần xếp hàng Kaggle).

## BƯỚC 4. BÁO TÀI NGUYÊN → PHÂN BỔ THẲNG KẾ HOẠCH (1 nút)
1. Báo bảng tài nguyên hiện có:

| Tài khoản | GPU (VRAM) | Slot trống | Quota / CU còn lại |
|---|---|---|---|

2. **Quy tắc phân bổ (không cần đo):** Mặc định **2 run song song / 1 session** trên RTX Pro 6000 (96 GB) — vừa nhẹ VRAM, vừa an toàn CPU và xong nhanh. Dùng đồng loạt **tất cả tài khoản và slot đang trống** để đẩy chạy song song tối đa.
3. Nêu rõ quyết định số run/session (vd: "Với RTX Pro 6000 96 GB, chạy **2 run/session**") và trình bảng phân bổ cụ thể từng tài khoản → từng phiên → đúng run (biến thể × tập × seed):

| Tài khoản | Phiên (Session) | Các run chạy song song trong phiên |
|---|---|---|

4. Nêu thư mục Drive dự kiến upload.
5. Nút: `Train ngay` / `Đổi số run/session` / `Hủy`.

## BƯỚC 5. TRAIN ĐỒNG LOẠT
Đẩy **cùng lúc tất cả các phiên đã chốt** lên các tài khoản trống (không chạy tuần tự từng tài khoản), mỗi phiên chạy song song các run đã gán. Không hỏi gì thêm. Báo người dùng ở các mốc: bắt đầu đẩy, mỗi phiên/run xong, có lỗi. Khi có lỗi, hiện nút `Chạy lại` / `Bỏ qua` / `Dừng`.

## BƯỚC 6. XONG
1. Tự chạy `test.py`, đóng gói `.tar`, tải về, upload lên Drive.
2. Báo bảng số liệu kèm dòng A4 cùng seed để so sánh.
3. Nút: `Điền vào Excel` / `Xong`.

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

**Bảng số liệu**
- Theo mẫu Excel của nhóm. HD95: MyoPS++ tính bằng mm, MyoPS380 tính bằng voxel.
- 1 seed: ghi `XX.XX`. Nhiều seed: ghi `Mean ± SD` (SD mẫu).
- Ghi lại commit, GPU, phiên bản torch.
