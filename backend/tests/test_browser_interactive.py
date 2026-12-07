"""Interactive real-browser (Chrome DevTools Protocol) and API error-state verification.

Starts no services on import; invoke as a script alongside live FastAPI (:8000)
and Vite (:5173), or via run_self_contained_e2e.py / --self-contained.
"""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, List

import httpx
import websockets

ROOT = Path(__file__).resolve().parents[2]
CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]
FRONTEND_URL = os.getenv("E2E_FRONTEND_URL", "http://127.0.0.1:5173")
API_BASE = os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000/api")


def find_browser() -> str:
    for c in CHROME_CANDIDATES:
        if os.path.exists(c):
            return c
    raise RuntimeError("No Chrome or Edge executable found for interactive browser verification.")


class CDPClient:
    def __init__(self, ws_url: str) -> None:
        self.ws_url = ws_url
        self._id = 0
        self.console_errors: List[str] = []
        self.exceptions: List[str] = []
        self._ws = None
        self._pending: Dict[int, asyncio.Future] = {}
        self._reader_task = None

    async def __aenter__(self):
        self._ws = await websockets.connect(self.ws_url, max_size=8_000_000)
        self._reader_task = asyncio.create_task(self._read_loop())
        await self.call("Runtime.enable")
        await self.call("Page.enable")
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._reader_task:
            self._reader_task.cancel()
        if self._ws:
            await self._ws.close()

    async def _read_loop(self) -> None:
        assert self._ws is not None
        try:
            async for raw in self._ws:
                msg = json.loads(raw)
                if "id" in msg and msg["id"] in self._pending:
                    fut = self._pending.pop(msg["id"])
                    if not fut.done():
                        fut.set_result(msg)
                elif msg.get("method") == "Runtime.consoleAPICalled":
                    params = msg.get("params", {})
                    if params.get("type") == "error":
                        args = [str(a.get("value") or a.get("description") or "") for a in params.get("args", [])]
                        text = " ".join(args)
                        # Ignore intentional negative-test 403/network console logs triggered by negative UI action
                        if "status of 403" not in text:
                            self.console_errors.append(text)
                elif msg.get("method") == "Runtime.exceptionThrown":
                    detail = msg.get("params", {}).get("exceptionDetails", {})
                    self.exceptions.append(str(detail.get("text") or detail))
        except asyncio.CancelledError:
            pass

    async def call(self, method: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
        assert self._ws is not None
        self._id += 1
        cid = self._id
        fut = asyncio.get_running_loop().create_future()
        self._pending[cid] = fut
        await self._ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        return await asyncio.wait_for(fut, timeout=20.0)

    async def eval_js(self, expr: str) -> Any:
        res = await self.call(
            "Runtime.evaluate",
            {"expression": expr, "awaitPromise": True, "returnByValue": True},
        )
        r = res.get("result", {}).get("result", {})
        if "exceptionDetails" in res.get("result", {}):
            raise RuntimeError(f"JS exception evaluating {expr[:80]}: {res['result']['exceptionDetails']}")
        return r.get("value")

    async def wait_for_text(self, needle: str, timeout_s: float = 25.0) -> str:
        deadline = time.time() + timeout_s
        last = ""
        while time.time() < deadline:
            last = await self.eval_js("document.body.innerText") or ""
            if needle in last:
                return last
            await asyncio.sleep(0.35)
        raise AssertionError(f"Timed out waiting for '{needle}' in page text. Snippet: {last[:400]}")


async def verify_browser_flows() -> Dict[str, Any]:
    browser = find_browser()
    user_data = tempfile.mkdtemp(prefix="cyberbias_cdp_")
    proc = subprocess.Popen(
        [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--remote-debugging-port=9229",
            f"--user-data-dir={user_data}",
            "--window-size=1440,1080",
            FRONTEND_URL,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        ws_url = None
        deadline = time.time() + 15.0
        while time.time() < deadline:
            try:
                with urllib.request.urlopen("http://127.0.0.1:9229/json", timeout=2.0) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                    page = next((t for t in targets if t.get("type") == "page"), None)
                    if page and page.get("webSocketDebuggerUrl"):
                        ws_url = page["webSocketDebuggerUrl"]
                        break
            except Exception:
                time.sleep(0.3)
        if not ws_url:
            raise RuntimeError("Could not attach to Chrome DevTools target on port 9229.")

        async with CDPClient(ws_url) as cdp:
            await cdp.wait_for_text("Cybersecurity Media Bias & Distortion Analytics", timeout_s=20.0)
            await cdp.wait_for_text("9,311", timeout_s=15.0)
            await cdp.wait_for_text("Four-Dimensional Source Bias Scorecard", timeout_s=15.0)

            # Interactive control 1: switch heatmap tab to Affected Industry
            await cdp.eval_js(
                "Array.from(document.querySelectorAll('button')).find(b => b.textContent.trim() === 'Affected Industry')?.click() || true"
            )
            await asyncio.sleep(0.4)
            body = await cdp.eval_js("document.body.innerText")
            assert "Technology & Software" in body, "Heatmap industry switch did not render Technology & Software"

            # Visit every navigation tab & verify interactive UI rendering
            tab_expectations = [
                ("Credibility", "Source Credibility vs. Bias Quadrant Matrix"),
                ("Rewrite Assistant", "Neutral Fact-Focused Technical Rewriter"),
                ("Convergence", "Cross-Source Story Convergence"),
                ("Echo Chamber", "Echo-Chamber & Cross-Source Consensus Index"),
                ("Alerts & RSS", "Live RSS Cybersecurity Feed Harvester"),
                ("Regional Gaps", "Regional Narrative Gap Analyzer"),
                ("Bayesian", "Bayesian Prior Simulator"),
                ("Audit Brief", "Executive Media Bias Audit Brief"),
                ("Methodology", "Computational Method for Quantification"),
            ]
            visited_tabs = []
            for label, expected in tab_expectations:
                ok = await cdp.eval_js(
                    f"""(() => {{
                        const btn = Array.from(document.querySelectorAll('nav button')).find(b => b.textContent.includes({json.dumps(label)}));
                        if (!btn) return false;
                        btn.click();
                        return true;
                    }})()"""
                )
                assert ok, f"Navbar button '{label}' not found"
                await cdp.wait_for_text(expected, timeout_s=15.0)
                visited_tabs.append(label)

                if label == "Alerts & RSS":
                    # Trigger Harvest & Recalculate -> verify 403 read-only UI error banner renders
                    await cdp.eval_js(
                        "Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Harvest & Recalculate')).click()"
                    )
                    await cdp.wait_for_text("disabled", timeout_s=10.0)

            # Live Analyzer end-to-end UI interaction (Preset + Run Bias Analysis + Social batch)
            await cdp.eval_js(
                "Array.from(document.querySelectorAll('nav button')).find(b => b.textContent.includes('Analyzer')).click()"
            )
            await cdp.wait_for_text("Real-Time Cybersecurity Bias Analyzer", timeout_s=10.0)
            await cdp.eval_js(
                "Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Deep Technical Intel')).click()"
            )
            await cdp.eval_js(
                "Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Run Bias Analysis')).click()"
            )
            await cdp.wait_for_text("SHAP: Headline Classification", timeout_s=45.0)
            analyzer_text = await cdp.eval_js("document.body.innerText")
            assert "SHAP: Predicted Reporting Tendency" in analyzer_text
            assert "Alternative Sources for the Same Incident" in analyzer_text
            assert "Diversity-Ranked Balanced Outlets" in analyzer_text

            await cdp.eval_js(
                "Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Social Post')).click()"
            )
            await cdp.wait_for_text("Analyze Sample X/Reddit Posts", timeout_s=10.0)
            await cdp.eval_js(
                "Array.from(document.querySelectorAll('button')).find(b => b.textContent.includes('Analyze Sample X/Reddit Posts')).click()"
            )
            await cdp.wait_for_text("Social Media Narrative Batch Summary", timeout_s=20.0)

            assert not cdp.exceptions, f"Uncaught browser JS exceptions: {cdp.exceptions}"
            assert not cdp.console_errors, f"Unexpected browser console errors: {cdp.console_errors}"
            return {
                "tabs_verified": ["Dashboard", "Analyzer"] + visited_tabs,
                "interactive_controls_verified": [
                    "Dashboard Heatmap switcher",
                    "Alerts & RSS HTTP 403 UI error banner",
                    "Live Analyzer preset + Qwen/ML/NER/SHAP submit",
                    "Social Post sample batch submit",
                ],
                "uncaught_exceptions": len(cdp.exceptions),
                "unexpected_console_errors": len(cdp.console_errors),
            }
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def verify_api_error_states() -> Dict[str, int]:
    with httpx.Client(base_url=API_BASE, timeout=45.0) as client:
        r_short = client.post("/analyze", json={"input_type": "text", "content": "too short"})
        assert r_short.status_code == 422, f"Expected 422 on short payload, got {r_short.status_code}"

        r_ssrf_loop = client.post("/analyze", json={"input_type": "url", "content": "http://127.0.0.1:8000/api/health"})
        assert r_ssrf_loop.status_code == 422

        r_ssrf_mapped = client.post("/analyze", json={"input_type": "url", "content": "http://[::ffff:127.0.0.1]/"})
        assert r_ssrf_mapped.status_code == 422

        r_noncyber = client.post("/analyze", json={"input_type": "text", "content": "Local bakery opens second downtown branch with sourdough menu every weekend."})
        assert r_noncyber.status_code == 422, f"Expected 422 for non-cyber text rejection, got {r_noncyber.status_code}"

        r_mut_rss = client.post("/recommendations/harvest-rss", json={"max_items": 3})
        assert r_mut_rss.status_code == 403

        r_bad_host = client.post("/analyze", json={"input_type": "url", "content": "https://nonexistent.invalid/test.html"})
        assert r_bad_host.status_code in (422, 502)

        return {
            "short_input": r_short.status_code,
            "ssrf_loopback": r_ssrf_loop.status_code,
            "ssrf_ipv4_mapped": r_ssrf_mapped.status_code,
            "noncyber_rejection": r_noncyber.status_code,
            "rss_mutation_blocked": r_mut_rss.status_code,
            "bad_public_host": r_bad_host.status_code,
        }


def main() -> int:
    err_res = verify_api_error_states()
    print("[PASS] API Error States:", json.dumps(err_res))
    browser_res = asyncio.run(verify_browser_flows())
    print("[PASS] Interactive Real Browser Verification:", json.dumps(browser_res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
