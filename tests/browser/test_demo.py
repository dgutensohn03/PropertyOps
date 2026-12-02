"""Browser regression coverage for the exported static application.
Run with pytest -q tests/browser after installing pytest-playwright and Chromium.
"""
import functools
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import pytest
from app.export_pages import export

pytest.importorskip("pytest_playwright")

@pytest.fixture(scope="session")
def demo_url(tmp_path_factory):
    directory=tmp_path_factory.mktemp("site")
    export(directory)
    handler=functools.partial(SimpleHTTPRequestHandler,directory=str(directory))
    server=ThreadingHTTPServer(("127.0.0.1",0),handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)

def ready(page,url,view="overview"):
    page.goto(url+"#"+view)
    page.locator("#app").wait_for(state="visible")
    page.locator("#view-"+view).wait_for(state="visible")

def test_all_views(page,demo_url):
    errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    ready(page,demo_url)
    for view in ["work-orders","properties","residents","board","schedule","team","activity","reports","data","briefing","intelligence","planning","improvements","turns","preventive","inventory","assets","vendors","budgets","learn","overview"]:
        page.evaluate("(view)=>location.hash=view",view)
        page.locator("#view-"+view).wait_for(state="visible")
    assert not errors,errors
    assert page.locator("#portfolio-health").inner_text()

def test_work_order_and_persistence(page,demo_url):
    ready(page,demo_url,"work-orders")
    page.locator("#new-order").click()
    page.locator("#edit-description").fill("Browser regression fictional repair")
    page.locator("#save-order").click()
    page.locator("#detail").wait_for(state="hidden")
    page.locator("#search").fill("Browser regression fictional repair")
    assert page.locator("#orders tr").count()==1
    page.reload()
    page.locator("#app").wait_for(state="visible")
    page.locator("#search").fill("Browser regression fictional repair")
    assert "Browser regression fictional repair" in page.evaluate("state.records.find(r=>r.description==='Browser regression fictional repair').description")

def test_role_and_search(page,demo_url):
    ready(page,demo_url)
    page.locator("#workspace-role").select_option("technician")
    page.locator("#view-assignments").wait_for(state="visible")
    assert page.locator("#workspace-tech").input_value()
    page.locator("#global-search").click()
    page.locator("#workspace-query").fill("Learning center")
    page.locator("#workspace-search-results button").first.click()
    page.locator("#view-learn").wait_for(state="visible")
    page.locator("#learning-lessons details").first.locator("summary").click()
    page.get_by_role("button",name="ETL",exact=True).click()
    assert "1 of 6" in page.locator("#learning-progress").inner_text()

def test_turn_and_stock_persistence(page,demo_url):
    ready(page,demo_url,"turns")
    check=page.locator("#turn-list input[type=checkbox]").first
    before=check.is_checked()
    check.set_checked(not before)
    page.reload()
    page.locator("#app").wait_for(state="visible")
    assert page.locator("#turn-list input[type=checkbox]").first.is_checked()!=before
    page.evaluate("location.hash='inventory'")
    page.locator("#view-inventory").wait_for(state="visible")
    page.get_by_role("button",name="Adjust stock",exact=True).first.click()
    page.locator("#stock-qty").fill("2")
    page.locator("#stock-reason").fill("Browser regression delivery")
    page.get_by_role("button",name="Record movement",exact=True).click()
    assert "Browser regression delivery" in page.locator("#stock-history").inner_text()

def test_mobile_and_report(page,demo_url):
    page.set_viewport_size({"width":390,"height":844})
    ready(page,demo_url)
    page.locator("#menu").click()
    assert page.locator("#menu").get_attribute("aria-expanded")=="true"
    reports=page.locator('#nav a[data-view="reports"]')
    group=reports.locator("xpath=ancestor::details[1]")
    assert not group.evaluate("(el)=>el.open")
    group.locator("summary").click()
    reports.click()
    page.locator("#view-reports").wait_for(state="visible")
    page.locator("#menu[aria-expanded=false]").wait_for(state="visible")
    page.locator("#report-property").select_option(index=1)
    assert "Executive maintenance report" in page.locator("#reports-list").inner_text()
    with page.expect_download() as download:
        page.locator("#report-download").click()
    assert download.value.suggested_filename=="propertyops-executive-summary.csv"

def test_separate_case_study(page,demo_url):
    ready(page,demo_url)
    assert page.locator("#view-implementation").count()==0
    page.locator("#case-link").click()
    page.wait_for_url(demo_url+"case-study/")
    assert "From maintenance requests" in page.locator("h1").inner_text()
    page.get_by_role("link",name="Explore the interactive demo").click()
    page.locator("#app").wait_for(state="visible")

def test_contextual_actions_and_mobile_filters(page,demo_url):
    page.set_viewport_size({"width":390,"height":844})
    ready(page,demo_url)
    assert page.locator("#new-order").is_visible()
    assert not page.locator("#filter-fields").is_visible()
    page.locator("#filter-toggle").click()
    assert page.locator("#filter-fields").is_visible()
    page.locator("#priority").select_option("urgent")
    assert page.locator("#filter-count").inner_text()=="1 active"
    page.locator("#filter-toggle").click()
    assert not page.locator("#filter-fields").is_visible()
    page.evaluate("location.hash='inventory'")
    page.locator("#view-inventory").wait_for(state="visible")
    assert not page.locator("#new-order").is_visible()
    assert not page.locator("#export").is_visible()
    assert page.locator("#new-inventory").is_visible()
