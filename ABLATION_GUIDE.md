# NGUYÊN TẮC TRAIN CẮT GIẢM MYOSEG / SPLITFUSE (dành cho AI)

## 1. CHỈ HỎI NGƯỜI DÙNG 4 ĐIỀU, RỒI CHỜ XÁC NHẬN
1. **Cắt giảm gì?** Tên biến thể và file YAML tương ứng (phải có trong repo).
2. **Trên tập nào?** MyoPS380, MyoPS++, hoặc cả hai.
3. **Seed nào?** Mặc định cả 5 seed: 1234, 1098, 1024, 2026, 6868.
4. **Tài khoản Kaggle nào chạy run nào?** Và thư mục Drive nào để lưu kết quả.

Mọi thứ khác đã cố định ở các mục dưới. **Không hỏi thêm, không tự đổi.**

## 2. THÔNG TIN CỐ ĐỊNH
- **Repo:** `https://github.com/nguyentranhuynhchi/MyoSeg.git`. Dùng commit mới nhất của `main` tại thời điểm train, và ghi lại hash đầy đủ của commit đó.
- **Hạ tầng:** MCP `session-hub` (`run_on_session`, `list_jobs`, `get_job_logs`, `download_job_outputs`). Máy `RtxPro6000`, offline (`enable_internet=false`).
- **Dữ liệu:** Kaggle dataset `nguyntrnhunhch/myoseg-full-data`, gồm:
  - `MyoPS380/Processed_data`
  - `MyoPSpp_UNet2D_ROI128_1mm.pkg` (giải nén bằng `zipfile`, rồi chạy `python3 -m preprocessing.myopspp_roi` để tạo cache)
  - `R50-ViT-B_16.npz`
- **Đối chứng:** A4 Full SplitFuse (22,830,666 tham số).

## 3. THAM SỐ TRAIN: GIỐNG A4 100%, CHỈ ĐỔI `--config`, `--seed`, `--run-id`
```sh
python3 train.py --base-config training/config/splitfuse.yaml --config <YAML> \
  --dataset <DS> --data-root <DATA> --list-dir <LIST> --label-order <LO> \
  --pretrained <R50> --run-root <ROOT>/<DS> --run-id SplitFuse_<TAG>_seed<SEED> \
  --seed <SEED> --epochs 300 --batch-size 16 --accum-steps 1 --img-size 128 \
  --no-val --amp bf16 --deterministic --num-workers 2 --cpu-threads 1 --no-tensorboard
```
| | MyoPS380 | MyoPS++ |
|---|---|---|
| `<DS>` | `myops380` | `myopspp_unet2d_roi128_1mm` |
| `<LO>` | `legacy` | `canonical` |
| `<LIST>` | `preprocessing/splits/myops380_no_val` | `<cache>/lists` |

- **`num_workers` luôn bằng 2**, kể cả khi chạy nhiều run song song. Đổi số này làm thay đổi augmentation, nên run không còn so được với A4.
- Nếu session bị cắt: chạy lại với `--resume`, bỏ `--pretrained`, giữ nguyên mọi tham số khác.

## 4. KIỂM TRA TRƯỚC KHI TRAIN (job CPU, trên từng tài khoản)
Sai một mục là **dừng và báo người dùng**.

| Kiểm | Phải bằng |
|---|---|
| sha256 của R50 | `ff009bf39bb4f9198b834cfe46aba2bfdaf730e933ab3e3c4b1edf4226eaafbe` |
| MyoPS380 `cache_sha256` | `f4c9885d3f6ede61f2bda5012913e554b8035a6857480b10180a316bc57582f4` (6,144 file) |
| MyoPS++: sha256 của `checksums.sha256` | `5aa1916c0d1ea8cac31820d204bba54fcf66dd8d4d8ee1c96b645a4f5090e650` |
| MyoPS++ cache sau khi tạo | 937 file; train ids `81fafb15…`, test ids `3152f8f6…`. **Không so `cache_sha256`** (luôn khác vì cache ghi đường dẫn) |
| Số tham số mô hình | In ra để người dùng duyệt |

Sau đó in lệnh train và phân bổ tài khoản. **Chờ người dùng đồng ý mới train.**

## 5. SAU KHI TRAIN
1. Checkpoint phải có `training_complete == True` và đủ 300 epoch.
2. Chạy `test.py` trên split `test_vol`.
3. Đóng mỗi run thành một file `<DS>_<TAG>_seed<SEED>.tar`, đặt trong `/kaggle/working/`.
4. Tải về và upload lên Drive theo cấu trúc: `Ablation/<MyoPS380 | MyoPS++>/<Nhóm cắt giảm>/<TAG>/seed<SEED>/`.
5. Lập bảng số liệu theo đúng mẫu Excel của nhóm (HD95: MyoPS++ tính bằng mm, MyoPS380 tính bằng voxel).
   - **Trước khi điền**, tính lại dòng A4 từ `metrics.json` của A4 theo cùng cách. Phải ra đúng số trong Excel; không khớp thì hỏi người dùng.
   - Chạy 1 seed: so với A4 **cùng seed**. Chạy nhiều seed: ghi `Mean ± SD`.
6. Báo cáo cuối: commit đã dùng, GPU, phiên bản torch, kết quả các bước kiểm, bảng số liệu, và những gì **chưa làm hoặc khác kế hoạch**.
