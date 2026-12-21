# NGUYÊN TẮC TRAIN CẮT GIẢM MYOSEG / SPLITFUSE (dành cho AI)

**Quy tắc chung:** Mỗi khi cần người dùng quyết định, hiện **nút bấm** (ví dụ `Đồng ý` / `Sửa` / `Hủy`), không hỏi bằng đoạn văn dài. Mọi báo cáo viết ngắn, dạng bảng.

## BƯỚC 1. HỎI
- "Muốn cắt giảm gì?" Người dùng trả lời bằng lời thường.
- Nút chọn seed: `5 seed (1234, 1098, 1024, 2026, 6868)` / `Chọn seed khác`.
- Nút chọn tập: `Cả 2 tập` / `MyoPS380` / `MyoPS++`.

## BƯỚC 2. AI TỰ ĐỐI CHIẾU VỚI REPO
Repo: `https://github.com/nguyentranhuynhchi/MyoSeg.git`, nhánh `main`, commit mới nhất.

Tìm YAML ứng với yêu cầu trong `training/config/ablation_*/`.
- **Có:** hiện TAG, YAML và cách hiểu yêu cầu, kèm nút `Đúng` / `Sai`.
- **Chưa có:** báo "Cắt giảm này chưa được thiết kế trong code" và dừng.
- **Nhiều YAML khớp:** mỗi YAML là một nút để người dùng chọn.

## BƯỚC 3. GIÀNH MÁY VÀ ĐO, RỒI ĐỀ XUẤT CÁCH TRAIN
1. Dùng `session-hub` (`sync_accounts`, `list_sessions`) để lấy các tài khoản đang trống RTX Pro 6000.
2. Trên session đầu tiên giành được, chạy thử **3 epoch** với K = 1, 2, 3, 4… run song song, cho đến khi VRAM hoặc tốc độ chạm trần. Đo:
   - giây/epoch
   - VRAM đỉnh
   - giờ ước tính cho 300 epoch
   - GPU-giờ cho mỗi run
3. Báo cáo một bảng ngắn, rồi đề xuất kế hoạch: K run/session, tài khoản nào chạy run nào, tổng thời gian.
   Điều kiện: mỗi session < 9.5 giờ, VRAM < 85%, chọn cách tốn ít GPU-giờ nhất.
4. Hiện thư mục Drive dự kiến upload: `NCKH_V2/Ablation/<MyoPS380 | MyoPS++>/<Nhóm>/<TAG>/seed<SEED>/`.
   - `<Nhóm>` lấy theo thư mục YAML: `ablation_arch` → `Architecture_Ablation`, `ablation_loss` → `Loss_Ablation`, `ablation_modality` → `Modality_Ablation`, `ablation_idea` → `Idea_Ablation`.
5. Nút: `Train theo kế hoạch này` / `Sửa` / `Hủy`.

## BƯỚC 4. TRAIN (CẤU HÌNH CỐ ĐỊNH, GIỐNG A4)
- Máy `RtxPro6000`, offline. Code nhúng vào script. Dữ liệu lấy từ Kaggle dataset `nguyntrnhunhch/myoseg-full-data`:
  - `MyoPS380/Processed_data`
  - `MyoPSpp_UNet2D_ROI128_1mm.pkg`: giải nén bằng `zipfile`, rồi chạy `python3 -m preprocessing.myopspp_roi` để tạo cache
  - `R50-ViT-B_16.npz`
- Copy dữ liệu sang `/tmp` trước khi train.
```sh
python3 train.py --base-config training/config/splitfuse.yaml --config <YAML> \
  --dataset <DS> --data-root <DATA> --list-dir <LIST> --label-order <LO> \
  --pretrained <R50> --run-root <ROOT>/<DS> --run-id SplitFuse_<TAG>_seed<SEED> \
  --seed <SEED> --epochs 300 --batch-size 16 --accum-steps 1 --img-size 128 \
  --no-val --amp bf16 --deterministic --num-workers 2 --cpu-threads 1 --no-tensorboard
```
| | `<DS>` | `<LO>` | `<LIST>` |
|---|---|---|---|
| MyoPS380 | `myops380` | `legacy` | `preprocessing/splits/myops380_no_val` |
| MyoPS++ | `myopspp_unet2d_roi128_1mm` | `canonical` | `<cache>/lists` |

- **Chỉ đổi `--config`, `--seed`, `--run-id`.** `num_workers` luôn bằng 2.
- Nếu session bị cắt: chạy lại với `--resume`, bỏ `--pretrained`.
- Báo người dùng ở các mốc: bắt đầu train, mỗi run xong, có lỗi. Khi có lỗi, hiện nút `Chạy lại` / `Bỏ qua`.

## BƯỚC 5. XONG
1. Mỗi run xong: chạy `test.py` trên split `test_vol`, đóng gói `<DS>_<TAG>_seed<SEED>.tar`, tải về, upload lên đúng thư mục Drive.
2. Báo bảng số liệu theo mẫu Excel của nhóm (HD95: MyoPS++ tính bằng mm, MyoPS380 tính bằng voxel), kèm dòng A4 cùng seed để so sánh.
   - Chạy nhiều seed: ghi `Mean ± SD`.
3. Ghi lại commit, GPU và phiên bản torch.
4. Nút: `Điền vào Excel` / `Xong`.
