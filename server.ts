import express from "express";
import { createProxyMiddleware } from "http-proxy-middleware";
import { spawn, exec } from "child_process";
import path from "path";

const app = express();
const PORT = 3000;
const STREAMLIT_PORT = 8501;

let isStarting = false;
let streamlitProc: any = null;

function startStreamlit() {
  if (isStarting) return;
  isStarting = true;

  console.log("Starting Streamlit background process...");

  streamlitProc = spawn(
    "python3",
    [
      "-m",
      "streamlit",
      "run",
      "streamlit_app/app.py",
      "--server.port",
      STREAMLIT_PORT.toString(),
      "--server.address",
      "127.0.0.1",
      "--server.headless",
      "true",
      "--server.enableCORS",
      "false",
      "--server.enableXsrfProtection",
      "false",
    ],
    {
      cwd: process.cwd(),
      stdio: "inherit",
    }
  );

  streamlitProc.on("error", (err: any) => {
    console.error("Failed to start Streamlit process:", err);
    isStarting = false;
    // Attempt automatic dependency installation if missing
    exec("python3 -m pip install --break-system-packages -r requirements.txt", (error) => {
      if (!error) {
        console.log("Dependencies installed successfully, restarting Streamlit in 3s...");
        setTimeout(startStreamlit, 3000);
      } else {
        setTimeout(startStreamlit, 5000);
      }
    });
  });

  streamlitProc.on("exit", (code: number, signal: string) => {
    console.warn(`Streamlit process exited with code ${code} and signal ${signal}`);
    isStarting = false;
    // Auto-restart after delay if it crashed
    setTimeout(startStreamlit, 3000);
  });
}

startStreamlit();

// Proxy middleware to forward all HTTP and WebSocket traffic to Streamlit
const streamlitProxy = createProxyMiddleware({
  target: `http://127.0.0.1:${STREAMLIT_PORT}`,
  changeOrigin: true,
  ws: true,
  on: {
    error: (err: any, req: any, res: any) => {
      if (res && typeof res.writeHead === "function" && !res.headersSent) {
        res.writeHead(503, {
          "Content-Type": "text/html",
        });
        res.end(`<!DOCTYPE html>
<html>
  <head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="3">
    <title>FIFA World Cup 2026 Analytics</title>
    <style>
      body {
        margin: 0;
        background: #0F172A;
        color: #F8FAFC;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-height: 100vh;
        text-align: center;
        padding: 20px;
      }
      .card {
        background: #1E293B;
        padding: 32px 40px;
        border-radius: 12px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.5);
        max-width: 480px;
      }
      .spinner {
        width: 40px;
        height: 40px;
        border: 4px solid #334155;
        border-top-color: #2563EB;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin: 0 auto 20px auto;
      }
      @keyframes spin {
        to { transform: rotate(360deg); }
      }
      h2 { margin: 0 0 10px 0; color: #60A5FA; font-size: 1.35rem; }
      p { margin: 0; color: #94A3B8; font-size: 0.95rem; line-height: 1.5; }
    </style>
  </head>
  <body>
    <div class="card">
      <div class="spinner"></div>
      <h2>FIFA World Cup 2026 Analytics</h2>
      <p>Starting up analysis engine & data pipelines...<br>Page will reload automatically in a moment.</p>
    </div>
  </body>
</html>`);
      }
    },
  },
});

app.use("/", streamlitProxy);

const server = app.listen(PORT, "0.0.0.0", () => {
  console.log(`Express proxy server running on http://0.0.0.0:${PORT} -> Streamlit 127.0.0.1:${STREAMLIT_PORT}`);
});

// Upgrade WebSocket connections for Streamlit live streaming
server.on("upgrade", (req: any, socket: any, head: any) => {
  if (streamlitProxy && typeof (streamlitProxy as any).upgrade === "function") {
    (streamlitProxy as any).upgrade(req, socket, head);
  }
});

