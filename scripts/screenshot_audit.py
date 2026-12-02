"""Capture real rendered static application and report viewport overflow."""
import functools
import json
import tempfile
import threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from app.export_pages import export

views=["overview","briefing","work-orders","properties","residents","board","schedule","team","turns","preventive","inventory","assets","vendors","budgets","intelligence","planning","improvements","activity","reports","data","learn"]
out=Path("screenshots")
out.mkdir(exist_ok=True)
report=[]
with tempfile.TemporaryDirectory() as temp:
    export(Path(temp))
    server=ThreadingHTTPServer(("127.0.0.1",0),functools.partial(SimpleHTTPRequestHandler,directory=temp))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{server.server_port}/"
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            for device,width,height in [("desktop",1440,1000),("tablet",1024,900),("mobile",390,844)]:
                page=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1,reduced_motion="reduce")
                errors=[]
                page.on("pageerror",lambda error:errors.append(str(error)))
                for view in views+["case-study"]:
                    errors.clear()
                    page.goto(url+("case-study/" if view=="case-study" else "#"+view))
                    if view!="case-study":
                        page.locator("#app").wait_for(state="visible")
                        page.locator("#view-"+view).wait_for(state="visible")
                    page.evaluate("document.fonts.ready")
                    page.evaluate("window.scrollTo(0,0)")
                    page.screenshot(path=out/f"{device}-{view}.png",full_page=False,animations="disabled")
                    size=page.evaluate("({viewport:innerWidth,document:document.documentElement.scrollWidth})")
                    report.append({"device":device,"view":view,"horizontal_overflow":size["document"]>size["viewport"]+1,"page_errors":list(errors)})
                page.goto(url+"#work-orders")
                page.locator("#app").wait_for(state="visible")
                page.locator("#new-order").click()
                page.screenshot(path=out/f"{device}-work-order-dialog.png",animations="disabled")
                page.close()
            browser.close()
    finally:
        server.shutdown()
(out/"audit.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
