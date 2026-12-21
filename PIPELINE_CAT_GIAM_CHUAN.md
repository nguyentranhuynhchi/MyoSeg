# NGUYÊN TẮC TRAIN CẮT GIẢM MYOSEG / SPLITFUSE (dành cho AI)

## 1. HỎI NGƯỜI DÙNG (CHỈ 2 CÂU)
1. **Muốn cắt giảm gì?** Người dùng mô tả bằng lời thường, ví dụ "bỏ attention".
2. **Seed nào, tập nào?** Mặc định: 5 seed (1234, 1098, 1024, 2026, 6868) × 2 tập (MyoPS380, MyoPS++).

Không hỏi gì thêm. Tự làm Mục 2, rồi trình **Phiếu xác nhận** (Mục 3).

## 2. AI TỰ LÀM (KHÔNG HỎI)

**a) Tìm thí nghiệm có sẵn trong repo.**
- Clone repo, lấy commit mới nhất của `main`.
- Tìm trong `training/config/ablation_*/*.yaml` và danh sách cờ `ARCH_ABLATION_FLAGS` (trong `training/models/__init__.py`) để xem mong muốn của người dùng ứng với YAML nào.
- **Có sẵn:** ghi lại TAG, đường dẫn YAML, các cờ bị tắt, và số tham số mô hình.
- **Chưa có:** báo rõ "cắt giảm này chưa được thiết kế trong code", nêu những phần code cần thêm. **Không train.**
- **Mơ hồ** (khớp nhiều YAML): liệt kê các lựa chọn để người dùng chọn.

**b) Kiểm xem đã train chưa.** Xem trên Drive (cấu trúc ở mục c). Seed nào đã có đủ checkpoint và `metrics.json` thì bỏ qua, không train lại.

**c) Thư mục Drive (tự suy ra).**
```text
NCKH_V2 (1CyCLLYVufiZARY3mcJIM6qyDKFWOzbTl)/Ablation/<MyoPS380 | MyoPS++>/<Nhóm>/<TAG>/seed<SEED>/
    checkpoints/splitfuse_seed<SEED>.pt
    logs_*/ (config.json, metrics.csv, train.log, splits/, test_results/metrics.json, per_case.csv)
```
- `<Nhóm>` lấy theo thư mục YAML: `ablation_arch` → `Architecture_Ablation`, `ablation_loss` → `Loss_Ablation`, `ablation_modality` → `Modality_Ablation`, `ablation_idea` → `Idea_Ablation`.
- Nhóm mới thì tạo thư mục theo đúng quy tắc tên này.

**d) Chọn tài khoản và chia seed.**
- Dùng `session-hub` (`sync_accounts`, `list_sessions(provider="kaggle")`) để tìm các tài khoản **đang trống RTX Pro 6000 và còn quota**.
- Mỗi session chạy nhiều run song song trên 1 GPU.
- Mặc định **4 run/session**. Tổng thời gian ước tính phải < 9.5 giờ.
- Nếu đã có số đo giây/epoch từ đợt trước thì tính theo số đó. Nếu chưa có, chạy thử 3 epoch rồi tính.
- Gom run sao cho ít session nhất, và các tài khoản xong gần cùng lúc.

## 3. PHIẾU XÁC NHẬN (trình người dùng, chờ "OK" mới chạy)
| Mục | Nội dung |
|---|---|
| Tôi hiểu yêu cầu là | … (ví dụ: bỏ SSPA và AG, giữ nguyên phần còn lại) |
| Thí nghiệm | TAG, YAML, các cờ bị tắt, số tham số (so với A4: 22,830,666) |
| Commit | hash đầy đủ |
| Tập × seed | … (ghi rõ seed nào đã có trên Drive nên bỏ qua) |
| Tài khoản → run | `acc_x`: [run…], `acc_y`: [run…]; số run/session; giờ ước tính |
| Lưu Drive | đường dẫn đầy đủ của từng run |

## 4. CỐ ĐỊNH, KHÔNG ĐƯỢC ĐỔI
- **Hạ tầng:** `session-hub`, máy `RtxPro6000`, offline (`enable_internet=false`). Không `git clone`, `pip install` hay upload Drive từ trong kernel; code được nhúng vào script. Dữ liệu lấy từ Kaggle dataset `nguyntrnhunhch/myoseg-full-data`, gồm `MyoPS380/Processed_data`, `MyoPSpp_UNet2D_ROI128_1mm.pkg`, `R50-ViT-B_16.npz`. File `.pkg` giải nén bằng `zipfile`, rồi chạy `python3 -m preprocessing.myopspp_roi` để tạo cache. Copy dữ liệu sang `/tmp` trước khi train.
- **Lệnh train (giống A4 100%; chỉ đổi `--config`, `--seed`, `--run-id`):**
```sh
python3 train.py --base-config training/config/splitfuse.yaml --config <YAML> \
  --dataset <DS> --data-root <DATA> --list-dir <LIST> --label-order <LO> \
  --pretrained <R50> --run-root <ROOT>/<DS> --run-id SplitFuse_<TAG>_seed<SEED> \
  --seed <SEED> --epochs 300 --batch-size 16 --accum-steps 1 --img-size 128 \
  --no-val --amp bf16 --deterministic --num-workers 2 --cpu-threads 1 --no-tensorboard
```
  - MyoPS380: `<DS>`=`myops380`, `<LO>`=`legacy`, `<LIST>`=`preprocessing/splits/myops380_no_val`
  - MyoPS++: `<DS>`=`myopspp_unet2d_roi128_1mm`, `<LO>`=`canonical`, `<LIST>`=`<cache>/lists`
  - `num_workers` **luôn = 2**, kể cả khi chạy song song.
  - Nếu session bị cắt: chạy lại với `--resume`, bỏ `--pretrained`.
- **Kiểm trước epoch 1** (sai một mục thì dừng):

| Kiểm | Phải bằng |
|---|---|
| sha256 của R50 | `ff009bf39bb4f9198b834cfe46aba2bfdaf730e933ab3e3c4b1edf4226eaafbe` |
| MyoPS380 `cache_sha256` | `f4c9885d3f6ede61f2bda5012913e554b8035a6857480b10180a316bc57582f4` (6,144 file) |
| MyoPS++: sha256 của `checksums.sha256` | `5aa1916c0d1ea8cac31820d204bba54fcf66dd8d4d8ee1c96b645a4f5090e650` |
| MyoPS++ cache | 937 file; train ids `81fafb15…`, test ids `3152f8f6…`. **Không so `cache_sha256`** của MyoPS++ (luôn khác vì cache ghi đường dẫn) |

## 5. SAU KHI TRAIN (TỰ LÀM)
1. Checkpoint phải có `training_complete == True` và đủ 300 epoch. Sau đó chạy `test.py` trên split `test_vol`, rồi đóng gói thành `<DS>_<TAG>_seed<SEED>.tar` trong `/kaggle/working/`.
2. Tải về và upload lên Drive đúng thư mục đã ghi trong Phiếu. Không upload trùng.
3. Lập bảng số liệu theo mẫu Excel của nhóm (HD95: MyoPS++ tính bằng mm, MyoPS380 tính bằng voxel).
   - **Trước khi điền**, tính lại dòng A4 từ `metrics.json` của A4 theo cùng cách. Phải khớp Excel; không khớp thì hỏi người dùng.
   - Chạy 1 seed: so với A4 cùng seed. Chạy nhiều seed: ghi `Mean ± SD`.
4. Báo cáo cuối: commit, GPU, phiên bản torch, kết quả các bước kiểm, bảng số liệu, và những gì **chưa làm hoặc khác Phiếu**.
5. Trong lúc chạy: báo người dùng khi bắt đầu, khi mỗi run xong, và khi có lỗi. Có lỗi thì không tự chạy lại khi chưa hỏi người dùng.
