import hmac, importlib, json, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from flask import Flask, Response, jsonify, request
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
    system = data.get("system")
    if system not in SKILLS:
        return jsonify(error="Thiếu hệ."), 400
    if data.get("chart"):  # lập lá số ngay, không cần AI
        result = run_chart(system, json.dumps(data["chart"], ensure_ascii=False))
        return jsonify(result), 400 if "error" in result else 200
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify(error="Thiếu nội dung."), 400

    def line(kind, value):
        return json.dumps({"type": kind, "value": value}, ensure_ascii=False) + "\n"

    def stream():
        try:
            history = [types.Content(role=h["role"], parts=[types.Part(text=h["text"])])
                       for h in data.get("history", [])]
            client = genai.Client()
            prompt = load_prompt(system)
            models = [os.getenv("GEMINI_MODEL", "gemini-3.8-flash"), "gemini-3.6-flash", "gemini-3.5-flash-lite"]
            for i, model in enumerate(models):
                sent = False
                try:
                    session = client.chats.create(
                        model=model, history=history,
                        config=types.GenerateContentConfig(system_instruction=prompt, tools=[run_chart]))
                    yield line("status", f"{model} đang đọc lá số...")
                    for part in session.send_message_stream(message):
                        if part.text:
                            sent = True
                            yield line("text", part.text)
                    return
                except errors.APIError as e:
                    if sent or e.code not in (429, 500, 503) or i == len(models) - 1:
                        raise
        except Exception as e:
            yield line("error", str(e)[:300])

    return Response(stream(), mimetype="application/x-ndjson", headers={"X-Accel-Buffering": "no"})
