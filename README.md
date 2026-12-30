# Numerologist Skills (Chuyên gia Mệnh lý Cyber của bạn)

Dự án này chia nhỏ các AI skill liên quan đến Thuật số (術數) truyền thống thành các mô-đun kỹ thuật có thể kiểm toán, tái sử dụng và từng bước mở rộng. Mục tiêu không phải là đóng gói mô hình để trở nên "giỏi huyền học hơn", mà là giảm thiểu tối đa ảo giác của nó trong việc Lập bàn (排盤), Tiêu chuẩn các phái (流派口徑), trình tự các bước và chuỗi diễn giải.

## Các Skill hiện có

| Thư mục | Hệ thống | Mục đích chính | Tính toán cố định / Phụ thuộc |
|---|---|---|---|
| `qimen-dunjia/` | Kỳ Môn Độn Giáp (奇門遁甲) | Đoán một sự việc, Trạch thời (擇時), Phương vị (方位), Xu cát tị hung (趨吉避凶) | Python CLI: `scripts/qimen_cli.py` |
| `ziwei-doushu/` | Tử Vi Đẩu Số (紫微斗數) | Giải đoán cấu trúc Bản mệnh bàn (本命盤), phân tích Cung vị (宮位), Đại hạn Lưu niên (大限流年) | Python CLI: `scripts/ziwei_cli.py` |
| `bazi/` | Tứ Trụ Bát Tự (四柱八字) | Nhật chủ (日主) vượng nhược, Cách cục (格局), Thập thần (十神), Đại vận Lưu niên (大運流年) | Python CLI: `scripts/bazi_cli.py` |

## Cấu trúc kho lưu trữ

- `SKILL.md`: Thuyết minh skill chính, điều kiện kích hoạt, quy trình làm việc, ràng buộc đầu ra
- `references/`: Tập hợp quy tắc, bảng thuật ngữ, ví dụ, giải thích tiêu chuẩn quy cách
- `scripts/`: Kịch bản bên ngoài sử dụng khi cần tính toán cứng (cả Kỳ Môn Độn Giáp [奇門遁甲], Tử Vi Đẩu Số [紫微斗數], Tứ Trụ Bát Tự [四柱八字] đều bao gồm)
- `core/calendar_core.py`: Phân tích đầu vào và chuyển đổi Giờ chân thái dương (真太陽時) dùng chung cho ba kịch bản. `scripts/calendar_core.py` của mỗi skill là bản sao được tạo ra (mỗi skill có thể cài đặt độc lập), chỉ sửa đổi `core/`, sau đó chạy `python tools/sync_core.py`; CI dùng `--check` để kiểm tra tính nhất quán của bản sao

## Nguyên tắc thiết kế

1. Hỏi thêm trước, xuất kết quả sau: Khi thông tin chưa đủ, ưu tiên bổ sung tham số, không gượng ép Lập bàn (排盤).
2. Thuê ngoài các phép tính xác định: Phàm là chuyển đổi lịch pháp, Lập bàn (排盤) cố định, tính toán có cấu trúc, ưu tiên giao cho kịch bản hoặc kết quả Lập bàn (排盤) đáng tin cậy.
3. Tuyên bố tiêu chuẩn phái trước, đưa ra kết luận sau: Phái nào, Quy tắc đổi ngày (換日規則), việc tính Tháng nhuận (閏月), quy tắc mặc định đều phải nói rõ ràng.
4. Chỉ đưa ra tham khảo có cấu trúc: Các tình huống rủi ro cao như sức khỏe, pháp lý, tài chính không thay thế cho lời khuyên chuyên môn thực tế.

## Bắt đầu nhanh

Nếu bạn muốn chạy kịch bản tính toán cố định của Kỳ Môn Độn Giáp (奇門遁甲):

```bash
pip install -r qimen-dunjia/scripts/requirements.txt
python qimen-dunjia/scripts/qimen_cli.py --input tmp/qimen_input.json --output tmp/qimen_output.json
```

Nếu bạn muốn chạy kịch bản Lập bàn (排盤) của Tử Vi Đẩu Số (紫微斗數):

```bash
pip install -r ziwei-doushu/scripts/requirements.txt
python ziwei-doushu/scripts/ziwei_cli.py --input tmp/ziwei_input.json --output tmp/ziwei_output.json
```

Nếu bạn muốn chạy kịch bản Lập bàn (排盤) của Bát Tự (八字):

```bash
pip install -r bazi/scripts/requirements.txt
python bazi/scripts/bazi_cli.py --input tmp/bazi_input.json --output tmp/bazi_output.json
```

Chạy toàn bộ kiểm thử:

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Why This Repo

Thay vì để LLM cắn răng nói bừa trong trạng thái "hiểu nửa vời", chi bằng tách riêng các bước then chốt:

- Dùng ràng buộc Prompt để kiểm soát thứ tự đặt câu hỏi và ranh giới đầu ra
- Dùng References để cố định thuật ngữ, tiêu chuẩn và thứ tự suy đoán
- Dùng kịch bản bên ngoài để gánh vác việc tính toán cứng

Làm như vậy ít nhất có thể giúp quá trình trở nên minh bạch hơn, lỗi dễ lộ ra hơn và ranh giới phiên bản cũng rõ ràng hơn.

## License

[MIT](LICENSE). Vui lòng giữ lại tuyên bố bản quyền khi sao chép lại, cải biên hoặc sử dụng cho dự án khác.

## Disclaimer

Nội dung kho lưu trữ này được dùng cho việc thể hiện kỹ thuật hóa và thử nghiệm ràng buộc AI của Thuật số (術數) truyền thống, không cấu thành lời khuyên quyết định thực tế về y tế, pháp lý, tài chính hay các vấn đề khác.

---
*Created as part of the AI Engineering of Traditional Divination (AI 术数工程化) initiative.*