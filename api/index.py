import hmac, importlib, json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from flask import Flask, jsonify, request
from google import genai
from google.genai import errors, types

ROOT = Path(__file__).resolve().parent.parent
SKILLS = {"bazi": ("bazi", "bazi_cli"), "ziwei": ("ziwei-doushu", "ziwei_cli"),
          "qimen": ("qimen-dunjia", "qimen_cli")}
sys.path += [str(ROOT / f / "scripts") for f, _ in SKILLS.values()]
app = Flask(__name__)


def run_chart(system: str, input_json: str) -> dict:
    """Lập lá số bằng script cố định của repo.

    Args:
        system: "bazi", "ziwei" hoặc "qimen".
        input_json: chuỗi JSON đầu vào đúng định dạng trong SKILL.md của hệ đó.
    """
    try:
        module = importlib.import_module(SKILLS[system][1])
        return module.build_output(json.loads(input_json))
    except (Exception, SystemExit) as e:
        return {"error": str(e)}


def load_prompt(system):
    now = datetime.now(timezone(timedelta(hours=7)))
    parts = ["Luôn trả lời bằng tiếng Việt, kèm chữ Hán cho thuật ngữ. Khi cần lập lá số, gọi công cụ "
             "run_chart, không tự tính. Múi giờ mặc định Asia/Ho_Chi_Minh, truyền vào location.timezone. "
             f"Bây giờ là {now:%Y-%m-%d %H:%M} (giờ Việt Nam)."]
    folder = ROOT / SKILLS[system][0]
    for f in [folder / "SKILL.md", *sorted((folder / "references").glob("*.md"))]:
        parts.append(f"\n\n===== {f.name} =====\n{f.read_text(encoding='utf-8')}")
    return "".join(parts)


@app.post("/api/chat")
@app.post("/api/index")
def chat():
    data = request.get_json(silent=True) or {}
    password = os.getenv("APP_PASSWORD", "")
    if not password or not hmac.compare_digest(str(data.get("password", "")).encode(), password.encode()):
        return jsonify(error="Sai mật khẩu (hoặc chưa đặt APP_PASSWORD)."), 401
    system, message = data.get("system"), str(data.get("message", "")).strip()
    if system not in SKILLS or not message:
        return jsonify(error="Thiếu hệ hoặc nội dung."), 400
    try:
        history = [types.Content(role=h["role"], parts=[types.Part(text=h["text"])])
                   for h in data.get("history", [])]
        client = genai.Client()
        prompt = load_prompt(system)
        models = [os.getenv("GEMINI_MODEL", "gemini-3.8-flash"), "gemini-3.6-flash", "gemini-3.5-flash-lite"]
        for i, model in enumerate(models):
            try:
                session = client.chats.create(
                    model=model, history=history,
                    config=types.GenerateContentConfig(system_instruction=prompt, tools=[run_chart]))
                return jsonify(reply=session.send_message(message).text or "Hãy gõ: tiếp tục")
            except errors.APIError as e:
                # quá tải hoặc hết hạn mức: thử model tiếp theo
                if e.code not in (429, 500, 503) or i == len(models) - 1:
                    raise
    except Exception as e:
        return jsonify(error=str(e)[:500]), 502
