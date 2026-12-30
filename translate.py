"""Việt hoá tài liệu của repo bằng Gemini. Chạy lại được: file đã dịch sẽ bỏ qua."""
import json, os, time
from pathlib import Path
from google import genai
from google.genai import errors

ROOT = Path(__file__).resolve().parent
done_file = ROOT / ".translated.json"
done = set(json.loads(done_file.read_text())) if done_file.exists() else set()
files = [ROOT / "README.md", *ROOT.glob("*.html"), *ROOT.glob("*/SKILL.md"), *ROOT.glob("*/references/*.md")]
if not os.getenv("GEMINI_API_KEY"):
    raise SystemExit("LỖI: thiếu GEMINI_API_KEY. Thêm ở Settings > Secrets and variables > Actions.")
client = genai.Client()
MODELS = [os.getenv("GEMINI_MODEL", "gemini-3.8-flash"), "gemini-3.6-flash", "gemini-3.5-flash-lite"]


def generate(text):
    for attempt in range(6):
        model = MODELS[attempt % len(MODELS)]
        try:
            return client.models.generate_content(model=model, contents=text)
        except errors.APIError as e:
            print(f"  {model} báo lỗi {e.code}: {e.message}")
            if e.code not in (429, 500, 503) or attempt == 5:
                raise
            time.sleep(30)

for f in files:
    name = f.relative_to(ROOT).as_posix()
    if name in done:
        continue
    print("Đang dịch", name)
    src = f.read_text(encoding="utf-8")
    res = generate(
        "Dịch toàn bộ file sau sang tiếng Việt, không tóm tắt, không bỏ đoạn nào. Giữ nguyên cấu trúc "
                 "Markdown/HTML, YAML, mã lệnh, tên trường JSON, giá trị tham số và đường dẫn. Thuật ngữ thuật số "
                 "ghi Hán Việt kèm chữ Hán trong ngoặc. Chỉ trả về nội dung file.\n\n" + src)
    if res.candidates[0].finish_reason.name != "STOP" or not res.text:
        print("  Bị cắt hoặc lỗi, giữ nguyên bản gốc.")
        continue
    f.write_text(res.text, encoding="utf-8")
    done.add(name)
    done_file.write_text(json.dumps(sorted(done)))
    time.sleep(15)
