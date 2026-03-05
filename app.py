"""
Simple web UI: http://localhost:5001
- View past newsletters
- Trigger a run (with or without sending email)
- Manage recipients inline
"""

from flask import Flask, render_template_string, request, redirect, url_for, send_from_directory
import os, glob
from dotenv import load_dotenv, set_key

load_dotenv()
app = Flask(__name__)
ENV_FILE = os.path.join(os.path.dirname(__file__), ".env")

PAGE = """
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Dual-Use Daily — Dashboard</title>
  <style>
    *{box-sizing:border-box;margin:0;padding:0}
    body{font-family:-apple-system,sans-serif;background:#f4f7fb;color:#1a1a2e}
    .nav{background:#0b1e3d;color:#fff;padding:16px 32px;display:flex;align-items:center;gap:16px}
    .nav h1{font-size:18px;font-weight:700;color:#fff}
    .nav span{font-size:12px;color:#7eb3f5}
    .main{max-width:800px;margin:32px auto;padding:0 20px}
    .card{background:#fff;border-radius:8px;padding:24px;margin-bottom:20px;
          box-shadow:0 1px 4px rgba(0,0,0,.07)}
    h2{font-size:15px;font-weight:700;margin-bottom:14px;color:#0b1e3d}
    .btn{display:inline-block;padding:9px 20px;border-radius:5px;font-size:13px;
         font-weight:600;text-decoration:none;border:none;cursor:pointer}
    .btn-primary{background:#1a56b0;color:#fff}
    .btn-green{background:#1a7a4a;color:#fff}
    .btn-red{background:#b01a1a;color:#fff}
    .btn+.btn{margin-left:8px}
    .alert{padding:10px 14px;border-radius:5px;margin-bottom:16px;font-size:13px}
    .alert-ok{background:#d4edda;color:#155724}
    .alert-err{background:#f8d7da;color:#721c24}
    ul{list-style:none}
    ul li{padding:7px 0;border-bottom:1px solid #f0f3f7;font-size:13px}
    ul li a{color:#1a56b0;text-decoration:none}
    ul li a:hover{text-decoration:underline}
    label{font-size:13px;font-weight:600;display:block;margin-bottom:5px}
    input,textarea{width:100%;padding:8px 10px;border:1px solid #d0d8e4;
                   border-radius:4px;font-size:13px;margin-bottom:10px}
    textarea{height:80px;resize:vertical}
    .hint{font-size:11px;color:#8fa7c8;margin-top:-8px;margin-bottom:10px}
  </style>
</head>
<body>
<div class="nav">
  <h1>Dual-Use Daily</h1>
  <span>European Defense Tech Newsletter Dashboard</span>
</div>
<div class="main">

  {% if message %}
  <div class="alert {{ 'alert-ok' if ok else 'alert-err' }}">{{ message }}</div>
  {% endif %}

  <!-- Actions -->
  <div class="card">
    <h2>Run Newsletter</h2>
    <a class="btn btn-primary" href="/run">Generate (no email)</a>
    <a class="btn btn-green" href="/run?send=1">Generate + Send Email</a>
  </div>

  <!-- Recipients -->
  <div class="card">
    <h2>Email Recipients</h2>
    <form method="POST" action="/save-recipients">
      <label>Recipients (one per line or comma-separated)</label>
      <textarea name="recipients">{{ recipients }}</textarea>
      <div class="hint">These will receive the newsletter when you click "Generate + Send Email"</div>
      <label>Sender Email</label>
      <input name="sender" value="{{ sender }}" placeholder="your@gmail.com">
      <label>Sender App Password</label>
      <input name="password" type="password" value="{{ password }}" placeholder="Gmail App Password">
      <div class="hint">Use a Gmail App Password, not your main password.</div>
      <button class="btn btn-primary" type="submit">Save Settings</button>
    </form>
  </div>

  <!-- Past newsletters -->
  <div class="card">
    <h2>Past Newsletters</h2>
    <ul>
      {% for f in files %}
        <li><a href="/output/{{ f }}" target="_blank">{{ f }}</a></li>
      {% else %}
        <li style="color:#8fa7c8">No newsletters generated yet.</li>
      {% endfor %}
    </ul>
  </div>

</div>
</body>
</html>
"""


def _get_files():
    return sorted(
        [os.path.basename(f) for f in glob.glob("output/dual-use-*.html")],
        reverse=True
    )


def _ctx(message=None, ok=True):
    return dict(
        files=_get_files(),
        message=message,
        ok=ok,
        recipients=os.getenv("RECIPIENTS", "").replace(",", "\n"),
        sender=os.getenv("SENDER_EMAIL", ""),
        password=os.getenv("SENDER_PASSWORD", ""),
    )


@app.route("/")
def index():
    return render_template_string(PAGE, **_ctx())


@app.route("/run")
def run():
    send_email = request.args.get("send") == "1"
    try:
        from run import main as run_main
        path = run_main(send_email=send_email)
        msg = f"Newsletter generated: {path}"
        if send_email:
            msg += " | Email sent (check logs for details)"
        return render_template_string(PAGE, **_ctx(msg, ok=True))
    except Exception as e:
        return render_template_string(PAGE, **_ctx(f"Error: {e}", ok=False))


@app.route("/save-recipients", methods=["POST"])
def save_recipients():
    recipients = request.form.get("recipients", "")
    sender     = request.form.get("sender", "")
    password   = request.form.get("password", "")

    # Normalise recipients to comma-separated
    recipients_clean = ",".join(
        r.strip() for r in recipients.replace("\n", ",").split(",") if r.strip()
    )

    if not os.path.exists(ENV_FILE):
        open(ENV_FILE, "w").close()

    set_key(ENV_FILE, "RECIPIENTS", recipients_clean)
    if sender:
        set_key(ENV_FILE, "SENDER_EMAIL", sender)
    if password:
        set_key(ENV_FILE, "SENDER_PASSWORD", password)

    # Reload env
    load_dotenv(override=True)

    return render_template_string(PAGE, **_ctx("Settings saved.", ok=True))


@app.route("/output/<path:filename>")
def serve_output(filename):
    return send_from_directory("output", filename)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    app.run(debug=True, port=port)
