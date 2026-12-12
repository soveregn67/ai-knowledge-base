"""FastAPI application setup."""

from html import escape

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from ai_knowledge_base.api.v1.health import router as health_router
from ai_knowledge_base.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the ASGI application using explicit or environment settings."""
    runtime_settings = settings or get_settings()
    app = FastAPI(
        title=runtime_settings.app_name,
        version="0.1.0",
        openapi_url="/openapi.json" if runtime_settings.debug else None,
        docs_url="/docs" if runtime_settings.debug else None,
        redoc_url="/redoc" if runtime_settings.debug else None,
    )

    allowed_origins = [str(origin).rstrip("/") for origin in runtime_settings.cors_origins]
    if allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=allowed_origins,
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Authorization", "Content-Type"],
        )

    app.include_router(health_router, prefix=runtime_settings.api_v1_prefix)

    @app.get("/", include_in_schema=False, response_class=HTMLResponse)
    async def index() -> HTMLResponse:
        """Render a lightweight status page for local and deployed environments."""
        docs_link = (
            '<a class="button" href="/docs">Open API docs</a>' if runtime_settings.debug else ""
        )
        health_url = f"{runtime_settings.api_v1_prefix}/health"
        app_title = escape(runtime_settings.app_name, quote=True)
        return HTMLResponse(
            f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{app_title}</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #17231e;
      --muted: #66736d;
      --green: #1f7a4d;
      --line: #dfe6e1;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      font-family: Georgia, "Times New Roman", serif;
      color: var(--ink);
      background: #f4f7f4;
    }}
    body::before {{
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background-image:
        linear-gradient(rgba(31, 122, 77, .055) 1px, transparent 1px),
        linear-gradient(90deg, rgba(31, 122, 77, .055) 1px, transparent 1px);
      background-size: 32px 32px;
      mask-image: linear-gradient(to bottom, black, transparent 82%);
    }}
    main {{
      position: relative;
      width: min(760px, calc(100% - 40px));
      margin: 0 auto;
      padding: clamp(64px, 12vh, 120px) 0 48px;
    }}
    .eyebrow {{
      margin: 0 0 18px;
      font: 700 12px/1.2 Arial, sans-serif;
      letter-spacing: .14em;
      text-transform: uppercase;
      color: var(--green);
    }}
    h1 {{
      max-width: 620px;
      margin: 0;
      font-size: clamp(42px, 8vw, 76px);
      line-height: .96;
      letter-spacing: 0;
      font-weight: 600;
    }}
    .rule {{ width: 64px; height: 3px; margin: 32px 0; background: var(--green); }}
    .status {{
      display: grid;
      grid-template-columns: 14px 1fr auto;
      gap: 16px;
      align-items: center;
      max-width: 620px;
      min-height: 82px;
      padding: 18px 20px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: rgba(255, 255, 255, .88);
      box-shadow: 0 12px 36px rgba(34, 67, 48, .06);
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: #4baf76;
      box-shadow: 0 0 0 5px #dff1e6;
    }}
    .status-copy strong {{ display: block; font: 700 15px/1.4 Arial, sans-serif; }}
    .status-copy span {{ color: var(--muted); font: 13px/1.5 Arial, sans-serif; }}
    code {{
      font: 12px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace;
      color: var(--muted);
    }}
    .actions {{ display: flex; gap: 10px; margin-top: 18px; }}
    .button {{
      display: inline-flex;
      align-items: center;
      min-height: 42px;
      padding: 0 16px;
      border: 1px solid var(--ink);
      border-radius: 6px;
      color: var(--ink);
      background: #fff;
      font: 700 13px/1 Arial, sans-serif;
      text-decoration: none;
    }}
    .button:hover {{ background: var(--ink); color: #fff; }}
    @media (max-width: 520px) {{
      main {{ width: calc(100% - 32px); padding-top: 56px; }}
      .status {{ grid-template-columns: 14px 1fr; }}
      .status code {{ grid-column: 2; }}
    }}
  </style>
</head>
<body>
  <main>
    <p class="eyebrow">AI Knowledge Base</p>
    <h1>Knowledge,<br>grounded.</h1>
    <div class="rule"></div>
    <section class="status" aria-live="polite">
      <span class="dot"></span>
      <div class="status-copy">
        <strong id="status">Checking service</strong>
        <span id="detail">Verifying the liveness endpoint</span>
      </div>
      <code>{health_url}</code>
    </section>
    <div class="actions"><a class="button" href="{health_url}">View health JSON</a>{docs_link}</div>
  </main>
  <script>
    fetch('{health_url}')
      .then(response => response.ok ? response.json() : Promise.reject())
      .then(data => {{
        document.getElementById('status').textContent = data.status === 'ok'
          ? 'Service is healthy'
          : 'Service is responding';
        document.getElementById('detail').textContent = 'The API is ready to receive requests';
      }})
      .catch(() => {{
      document.querySelector('.dot').style.background = '#c84e48';
      document.querySelector('.dot').style.boxShadow = '0 0 0 5px #f3dedd';
      document.getElementById('status').textContent = 'Service unavailable';
      document.getElementById('detail').textContent = 'The liveness endpoint could not be reached';
      }});
  </script>
</body>
</html>""",
        )

    return app


app = create_app()
