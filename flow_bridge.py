"""CLI bridge to control Flow Browser 9.3.0 (veo-auto) via WebView2 CDP on port 9333.

Supports Text to Video, Frame to Video, and Ingredients to Video (with local
character/reference image upload via CDP DOM.setFileInputFiles), plus model,
aspect ratio, duration, and resolution configuration.
"""

import argparse
import asyncio
import glob
import json
import os
import shutil
import subprocess
import time
import urllib.request
from datetime import datetime
import websockets

CDP_URL = os.getenv("FLOW_CDP_URL", "http://127.0.0.1:9333/json")
FLOW_EXE = os.getenv("FLOW_EXE", r"D:\Flow Browser 8.0.18\Flow Browser 9.3.0.exe")
DEFAULT_USER = os.getenv("FLOW_USER", "")
DEFAULT_PASS = os.getenv("FLOW_PASS", "")
D_TMP_DIR = os.getenv("FLOW_TMP_DIR", r"D:\AI Influncer Page\tmp")

os.makedirs(D_TMP_DIR, exist_ok=True)
os.environ["TEMP"] = D_TMP_DIR
os.environ["TMP"] = D_TMP_DIR


async def set_download_path(download_dir: str):
    """Redirect WebView2/Chromium downloads to D: via CDP Browser.setDownloadBehavior."""
    os.makedirs(download_dir, exist_ok=True)
    targets = get_targets()
    if not targets:
        return {"ok": False, "error": "no targets"}
    ws_url = targets[0]["webSocketDebuggerUrl"]
    try:
        async with websockets.connect(ws_url, max_size=None) as ws:
            await _cdp_call(ws, 1, "Browser.setDownloadBehavior", {
                "behavior": "allow",
                "downloadPath": os.path.abspath(download_dir),
                "eventsEnabled": True,
            })
        return {"ok": True, "downloadPath": os.path.abspath(download_dir)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def get_targets():
    with urllib.request.urlopen(CDP_URL, timeout=3) as r:
        return json.loads(r.read().decode("utf-8"))


async def _cdp_call(ws, req_id: int, method: str, params: dict | None = None):
    payload = {"id": req_id, "method": method}
    if params is not None:
        payload["params"] = params
    await ws.send(json.dumps(payload))
    while True:
        msg = json.loads(await ws.recv())
        if msg.get("id") == req_id:
            if "error" in msg:
                raise RuntimeError(f"CDP {method} error: {msg['error']}")
            return msg.get("result", {})


async def eval_target(url_substr: str, expr: str):
    targets = get_targets()
    matches = [t for t in targets if url_substr in t.get("url", "")]
    if not matches:
        raise RuntimeError(f"No CDP target matching '{url_substr}'")
    ws_url = matches[0]["webSocketDebuggerUrl"]
    async with websockets.connect(ws_url, max_size=None) as ws:
        res = await _cdp_call(
            ws, 1, "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
        )
        val = res.get("result", {}).get("value")
        try:
            return json.loads(val) if isinstance(val, str) else val
        except Exception:
            return val


async def upload_reference_images(image_paths: list[str]) -> dict:
    abs_paths = [os.path.abspath(p) for p in image_paths]
    missing = [p for p in abs_paths if not os.path.isfile(p)]
    if missing:
        raise FileNotFoundError(f"Reference image(s) not found: {missing}")

    targets = get_targets()
    matches = [t for t in targets if "veo-auto" in t.get("url", "")]
    if not matches:
        raise RuntimeError("No CDP target matching 'veo-auto'")
    ws_url = matches[0]["webSocketDebuggerUrl"]
    async with websockets.connect(ws_url, max_size=None) as ws:
        await _cdp_call(ws, 1, "DOM.enable")
        doc = await _cdp_call(ws, 2, "DOM.getDocument", {"depth": 1})
        root_id = doc["root"]["nodeId"]
        q = await _cdp_call(
            ws, 3, "DOM.querySelector",
            {"nodeId": root_id, "selector": 'input[type="file"][accept*="image"]'},
        )
        node_id = q.get("nodeId", 0)
        if not node_id:
            raise RuntimeError("No image file input found (make sure mode is 'Ingredients to Video' or 'Frame to Video').")
        await _cdp_call(ws, 4, "DOM.setFileInputFiles", {"nodeId": node_id, "files": abs_paths})
        await asyncio.sleep(0.8)
        return {"uploaded": abs_paths, "count": len(abs_paths)}


def ensure_launched():
    try:
        if any("app-shell.html" in t.get("url", "") for t in get_targets()):
            return
    except Exception:
        pass

    subprocess.run(["taskkill", "/F", "/IM", os.path.basename(FLOW_EXE)], capture_output=True)
    subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         "Get-CimInstance Win32_Process -Filter \"Name='msedgewebview2.exe'\" | "
         "Where-Object { $_.CommandLine -like '*FlowCreator*' } | "
         "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
        capture_output=True,
    )
    time.sleep(1.5)
    env = os.environ.copy()
    env["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = "--remote-debugging-port=9333"
    subprocess.Popen(
        [FLOW_EXE], cwd=os.path.dirname(FLOW_EXE), env=env,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
    )
    for _ in range(30):
        time.sleep(1)
        try:
            targets = get_targets()
            if any("app-shell.html" in t.get("url", "") for t in targets):
                time.sleep(1)
                return
        except Exception:
            pass
    raise RuntimeError("Flow Browser 9.3.0 did not expose app-shell.html on port 9333 in time.")


async def ensure_ready(user: str, password: str):
    state = await eval_target("app-shell.html", """(() => {
        const login = document.getElementById('login-screen');
        const hub = document.getElementById('workspace-hub-screen');
        const veoBtn = document.getElementById('btn-toggle-veo-auto');
        return JSON.stringify({
            loginHidden: login?.classList.contains('hidden'),
            hubHidden: hub?.classList.contains('hidden'),
            veoVisible: veoBtn ? getComputedStyle(veoBtn).display !== 'none' : false
        });
    })()""")

    if not state.get("loginHidden"):
        await eval_target("app-shell.html", f"""(() => {{
            const u = document.getElementById('client-username');
            const p = document.getElementById('client-password');
            const b = document.getElementById('btn-login-submit');
            u.value = {json.dumps(user)};
            p.value = {json.dumps(password)};
            u.dispatchEvent(new Event('input', {{bubbles: true}}));
            p.dispatchEvent(new Event('input', {{bubbles: true}}));
            b.click();
        }})()""")
        await asyncio.sleep(5)

    state = await eval_target("app-shell.html", """(() => {
        const hub = document.getElementById('workspace-hub-screen');
        const veoBtn = document.getElementById('btn-toggle-veo-auto');
        return JSON.stringify({
            hubHidden: hub?.classList.contains('hidden'),
            veoVisible: veoBtn ? getComputedStyle(veoBtn).display !== 'none' : false
        });
    })()""")

    if not state.get("hubHidden"):
        await eval_target("app-shell.html", 'document.getElementById("hub-hero-primary-btn").click()')
        for _ in range(15):
            await asyncio.sleep(1)
            st = await eval_target("app-shell.html", 'getComputedStyle(document.getElementById("btn-toggle-veo-auto")).display !== "none"')
            if st:
                break

    if not any("veo-auto" in t.get("url", "") for t in get_targets()):
        await eval_target("app-shell.html", 'document.getElementById("btn-toggle-veo-auto").click()')
        await asyncio.sleep(2)


async def configure_settings(
    model: str | None = None,
    aspect: str | None = None,
    duration: str | None = None,
    resolution: str | None = None,
):
    targets_map = [v for v in (model, aspect, duration, resolution) if v]
    if not targets_map:
        return {"skipped": True}

    expr = f"""(async () => {{
        const sleep = ms => new Promise(r => setTimeout(r, ms));
        const setTab = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Setting');
        if (setTab) setTab.click();
        await sleep(350);

        const desired = {json.dumps(targets_map)};
        const applied = [];
        const selects = [...document.querySelectorAll('.p-select')].filter(s => s.offsetParent !== null);

        for (const want of desired) {{
            let matched = false;
            for (const s of selects) {{
                const cur = s.innerText.trim();
                if (cur === want) {{
                    applied.push({{want, status: 'already_set'}});
                    matched = true;
                    break;
                }}
                s.click();
                await sleep(220);
                const opt = [...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim() === want);
                if (opt) {{
                    opt.dispatchEvent(new MouseEvent('mousedown', {{bubbles: true}}));
                    opt.dispatchEvent(new MouseEvent('mouseup', {{bubbles: true}}));
                    opt.click();
                    await sleep(250);
                    applied.push({{want, status: 'selected'}});
                    matched = true;
                    break;
                }}
                document.body.click();
                await sleep(120);
            }}
            if (!matched) applied.push({{want, status: 'not_found'}});
        }}

        const saveBtn = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Save Settings' && b.offsetParent !== null);
        if (saveBtn) {{
            saveBtn.click();
            await sleep(300);
        }}
        return JSON.stringify({{applied, saved: Boolean(saveBtn)}});
    }})()"""
    return await eval_target("veo-auto", expr)


async def run_prompts(
    prompts: list[str],
    concurrency: int,
    mode: str = "Text to Video",
    images: list[str] | None = None,
    dry_run: bool = False,
):
    joined = "\n\n".join(p.strip() for p in prompts if p.strip())

    prep_expr = f"""(async () => {{
        const sleep = ms => new Promise(r => setTimeout(r, ms));
        const ctrl = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Control');
        if (ctrl) ctrl.click();
        await sleep(300);

        const modeBtn = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === {json.dumps(mode)});
        if (!modeBtn) return JSON.stringify({{ok: false, error: 'Mode button not found: ' + {json.dumps(mode)}}});
        modeBtn.click();
        await sleep(450);

        const sel = [...document.querySelectorAll('.p-select')].find(el => el.offsetParent !== null && el.innerText.includes('prompt'));
        if (sel && !sel.innerText.trim().startsWith('{concurrency}')) {{
            sel.click();
            await sleep(350);
            const opt = [...document.querySelectorAll('[role=option]')].find(o => o.innerText.trim().startsWith('{concurrency}'));
            if (opt) {{
                opt.dispatchEvent(new MouseEvent('mousedown', {{bubbles: true}}));
                opt.dispatchEvent(new MouseEvent('mouseup', {{bubbles: true}}));
                opt.click();
                await sleep(300);
            }}
        }}
        return JSON.stringify({{ok: true, mode: {json.dumps(mode)}}});
    }})()"""
    prep_res = await eval_target("veo-auto", prep_expr)
    if not isinstance(prep_res, dict) or not prep_res.get("ok"):
        return prep_res

    upload_res = None
    if images:
        # Always verify image thumbnail is attached in Ingredients mode; never skip blindly on Clip 1
        has_thumb = await eval_target("veo-auto", 'document.querySelectorAll("img").length > 0')
        if has_thumb:
            upload_res = {"skipped": True, "reason": "image thumbnail already attached in veo-auto"}
        else:
            upload_res = await upload_reference_images(images)

    fill_expr = f"""(async () => {{
        const sleep = ms => new Promise(r => setTimeout(r, ms));
        const ta = document.querySelector('textarea');
        if (!ta) return JSON.stringify({{ok: false, error: 'Prompt textarea not found'}});
        ta.focus();
        const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
        setter.call(ta, {json.dumps(joined)});
        ta.dispatchEvent(new Event('input', {{bubbles: true}}));
        ta.dispatchEvent(new Event('change', {{bubbles: true}}));
        await sleep(500);

        const runBtn = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Run' && b.offsetParent !== null);
        if (!runBtn) return JSON.stringify({{ok: false, error: 'Run button not found'}});
        if ({json.dumps(dry_run)}) {{
            return JSON.stringify({{ok: true, dryRun: true, runEnabled: !runBtn.disabled, promptCount: {len(prompts)}, mode: {json.dumps(mode)}, concurrency: {concurrency}}});
        }}
        if (runBtn.disabled) return JSON.stringify({{ok: false, error: 'Run button disabled'}});
        runBtn.scrollIntoView({{block: 'center'}});
        await sleep(200);
        runBtn.click();
        await sleep(1000);
        return JSON.stringify({{ok: true, dryRun: false, promptCount: {len(prompts)}, mode: {json.dumps(mode)}, concurrency: {concurrency}}});
    }})()"""
    fill_res = await eval_target("veo-auto", fill_expr)
    if isinstance(fill_res, dict) and upload_res:
        fill_res["images"] = upload_res
    return fill_res


def _snapshot_mp4s(download_dir: str) -> dict[str, float]:
    """Return {abs_path: mtime} for all .mp4 files under download_dir."""
    found = {}
    for p in glob.glob(os.path.join(download_dir, "**", "*.mp4"), recursive=True):
        try:
            found[os.path.abspath(p)] = os.path.getmtime(p)
        except OSError:
            pass
    return found


def _wait_for_new_mp4(download_dir: str, before: dict[str, float], timeout_s: int = 240) -> str:
    """Wait until a new, size-stable .mp4 file appears under download_dir."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        after = _snapshot_mp4s(download_dir)
        new_files = [
            p for p, mtime in after.items()
            if p not in before or mtime > before[p] + 1.0
        ]
        # Prefer veo-folder-1 / _1080p files if multiple appeared
        new_files.sort(key=lambda p: ("_1080p" in os.path.basename(p), "veo-folder" in p, after[p]), reverse=True)
        for cand in new_files:
            try:
                s1 = os.path.getsize(cand)
                if s1 < 100_000:
                    continue
                time.sleep(2.0)
                s2 = os.path.getsize(cand)
                if s1 == s2 and s2 >= 100_000:
                    return cand
            except OSError:
                continue
        time.sleep(3.0)
    raise TimeoutError(f"Timed out after {timeout_s}s waiting for new 1080p .mp4 in {download_dir}")


def combine_clips_ffmpeg(clip_paths: list[str], output_mp4: str) -> dict:
    """Seamlessly combine native 1080p clips in sequence without re-scaling."""
    if not clip_paths:
        raise ValueError("No clips provided to combine.")
    os.makedirs(os.path.dirname(os.path.abspath(output_mp4)), exist_ok=True)
    t0 = time.time()

    inputs = []
    filter_parts = []
    for i, cp in enumerate(clip_paths):
        inputs.extend(["-i", os.path.abspath(cp)])
        # Preserve native Google Cloud 1080p pixels untouched (no FFmpeg re-scaling)
        filter_parts.append(
            f"[{i}:v:0]fps=30,format=yuv420p[v{i}];"
            f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo[a{i}]"
        )
    concat_in = "".join(f"[v{i}][a{i}]" for i in range(len(clip_paths)))
    filter_complex = ";".join(filter_parts) + f";{concat_in}concat=n={len(clip_paths)}:v=1:a=1[outv][outa]"

    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", filter_complex,
        "-map", "[outv]", "-map", "[outa]",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
        os.path.abspath(output_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg combine failed:\n{proc.stderr[-1500:]}")
    return {
        "output_mp4": os.path.abspath(output_mp4),
        "bytes": os.path.getsize(output_mp4),
        "combine_seconds": round(time.time() - t0, 1),
    }


async def _clear_prompt_box():
    await eval_target("veo-auto", """(async () => {
        const sleep = ms => new Promise(r => setTimeout(r, ms));
        const ctrl = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Control');
        if (ctrl) ctrl.click();
        await sleep(250);
        const clr = [...document.querySelectorAll('button')].find(b => b.innerText.trim() === 'Clear' && b.offsetParent !== null);
        if (clr) clr.click();
        await sleep(250);
    })()""")


async def run_sequential_1080p_pipeline(
    prompts: list[str],
    mode: str,
    images: list[str] | None,
    output_dir: str,
    download_dir: str,
    clip_timeout_s: int = 240,
) -> dict:
    """Submit 1 clip at a time in native Google 1080p, wait for each download, then stitch in sequence."""
    os.makedirs(output_dir, exist_ok=True)
    batch_t0 = time.time()
    clip_records = []
    ordered_clips = []

    for idx, prompt in enumerate(prompts, start=1):
        clip_t0 = time.time()
        print(f"[Pipeline] Clip {idx}/{len(prompts)}: submitting (native 1080p, concurrency=1)...", flush=True)
        before = _snapshot_mp4s(download_dir)
        await _clear_prompt_box()
        submit_res = await run_prompts(
            prompts=[prompt],
            concurrency=1,
            mode=mode,
            images=images if idx == 1 else None,
            dry_run=False,
        )
        if not isinstance(submit_res, dict) or not submit_res.get("ok"):
            raise RuntimeError(f"Clip {idx} submit failed: {submit_res}")

        downloaded_path = await asyncio.to_thread(_wait_for_new_mp4, download_dir, before, clip_timeout_s)
        dest_path = os.path.join(output_dir, f"clip_{idx:02d}.mp4")
        shutil.copy2(downloaded_path, dest_path)
        elapsed_clip = round(time.time() - clip_t0, 1)
        size_mb = round(os.path.getsize(dest_path) / (1024 * 1024), 2)
        print(f"[Pipeline] Clip {idx}/{len(prompts)} DONE in {elapsed_clip}s -> {dest_path} ({size_mb} MB)", flush=True)
        ordered_clips.append(dest_path)
        clip_records.append({
            "clip": idx,
            "source_download": downloaded_path,
            "saved_path": dest_path,
            "elapsed_seconds": elapsed_clip,
            "size_mb": size_mb,
        })

    final_mp4 = os.path.join(output_dir, "final_reel_1080p.mp4")
    print(f"[Pipeline] Combining {len(ordered_clips)} clips into {final_mp4}...", flush=True)
    combine_res = combine_clips_ffmpeg(ordered_clips, final_mp4)
    total_elapsed = round(time.time() - batch_t0, 1)

    report = {
        "ok": True,
        "mode": mode,
        "resolution": "1080p (native Google Cloud upscale)",
        "clip_count": len(ordered_clips),
        "clips": clip_records,
        "final_video": combine_res,
        "total_elapsed_seconds": total_elapsed,
    }
    report_path = os.path.join(output_dir, "pipeline_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    report["report_path"] = report_path
    return report


def main():
    parser = argparse.ArgumentParser(description="Flow Browser 9.3.0 AI Video Bridge")
    parser.add_argument("--prompts", nargs="+", help="One or more video prompts")
    parser.add_argument("--file", help="Path to a .txt file with prompts separated by blank lines")
    parser.add_argument("--mode", choices=["Text to Video", "Frame to Video", "Ingredients to Video"],
                        help="Generation mode (auto-selects 'Ingredients to Video' when --images is given)")
    parser.add_argument("--images", nargs="+", help="One or more local reference image paths")
    parser.add_argument("--model", help="Video model, e.g. 'Veo 3.1 - Fast', 'Veo 3.1 - Quality', 'Veo 3.1 - Lite', 'Omni 1.1 Flash'")
    parser.add_argument("--aspect", help="Aspect ratio, e.g. '9:16 (Shorts/Reels)' or '16:9 (YouTube)'")
    parser.add_argument("--duration", help="Clip duration, e.g. '8 seconds' or '10 seconds'")
    parser.add_argument("--resolution", help="Download resolution, e.g. '720p', '1080p', '4K'")
    parser.add_argument("--concurrency", type=int, default=2, choices=[1, 2, 3, 4, 5, 6], help="Parallel prompts (1-6, default 2)")
    parser.add_argument("--pipeline", "--combine", dest="pipeline", action="store_true",
                        help="Sequential Native Google 1080p pipeline: generate & download each clip 1-by-1, then combine in sequence with FFmpeg")
    parser.add_argument("--output-dir", default=r"D:\AI Influncer Page\output",
                        help="Output folder on D: for --pipeline clips and final_reel_1080p.mp4")
    parser.add_argument("--download-dir", default=r"D:\AI Influncer Page\downloads",
                        help="Default folder to watch for downloaded Flow Browser MP4s (default: D:\\AI Influncer Page\\downloads)")
    parser.add_argument("--clip-timeout", type=int, default=240, help="Max seconds to wait per clip download in --pipeline mode (default: 240)")
    parser.add_argument("--dry-run", action="store_true", help="Configure settings, upload images, and paste prompts without clicking Run")
    parser.add_argument("--user", default=DEFAULT_USER)
    parser.add_argument("--password", default=DEFAULT_PASS)
    args = parser.parse_args()

    prompts = []
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            prompts.extend([p.strip() for p in f.read().split("\n\n") if p.strip()])
    if args.prompts:
        prompts.extend(args.prompts)
    if not prompts:
        parser.error("Provide --prompts or --file")

    mode = args.mode or ("Ingredients to Video" if args.images else "Text to Video")
    resolution = args.resolution or ("1080p" if args.pipeline else None)

    ensure_launched()
    asyncio.run(ensure_ready(args.user, args.password))
    asyncio.run(set_download_path(args.download_dir))
    settings_res = asyncio.run(configure_settings(
        model=args.model, aspect=args.aspect, duration=args.duration, resolution=resolution,
    ))

    if args.pipeline and not args.dry_run:
        out_dir = os.path.join(
            args.output_dir,
            f"reel_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        )
        pipe_res = asyncio.run(run_sequential_1080p_pipeline(
            prompts=prompts,
            mode=mode,
            images=args.images,
            output_dir=out_dir,
            download_dir=args.download_dir,
            clip_timeout_s=args.clip_timeout,
        ))
        print(json.dumps({"settings": settings_res, "pipeline": pipe_res}, indent=2))
    else:
        run_res = asyncio.run(run_prompts(
            prompts=prompts, concurrency=args.concurrency, mode=mode, images=args.images, dry_run=args.dry_run,
        ))
        print(json.dumps({"settings": settings_res, "run": run_res}, indent=2))


if __name__ == "__main__":
    main()
