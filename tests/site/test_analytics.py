"""A-2.1 and A-2.2."""
import re

KIT = re.compile(r"https://app\.kit\.com/forms/.*/subscriptions")


def events(page, name):
    return page.evaluate("""(name) => window.dataLayer
        .map(a => Array.from(a)).filter(a => a[0] === 'event' && a[1] === name).length""", name)


def test_gtag_present(page, site_url):
    page.goto(site_url)
    cfg = page.evaluate("window.SITE_CONFIG")
    assert re.fullmatch(r"G-[A-Z0-9]+", cfg["ga4MeasurementId"])
    configured = page.evaluate("window.dataLayer.map(a => Array.from(a)).filter(a => a[0] === 'config').map(a => a[1])")
    assert configured == [cfg["ga4MeasurementId"]]
    src = page.locator("script[src*='googletagmanager.com/gtag/js']").get_attribute("src")
    assert src.endswith("id=" + cfg["ga4MeasurementId"])


def submit(page, site_url, status):
    page.route(KIT, lambda route: route.fulfill(status=status, content_type="application/json", body="{}"))
    page.goto(site_url + "?utm_source=x&utm_medium=social&utm_campaign=specs-as-primitive&utm_content=p-001")
    page.fill("#email", "test@example.com")
    page.click("button[type=submit]")
    page.wait_for_function("document.getElementById('signup-message').textContent.length > 0")


def test_signup_fires_event_once(page, site_url):
    submit(page, site_url, 200)
    assert events(page, "generate_lead") == 1
    params = page.evaluate("""window.dataLayer.map(a => Array.from(a))
        .find(a => a[0] === 'event' && a[1] === 'generate_lead')[2]""")
    assert params == {"method": "kit_form", "campaign": "specs-as-primitive", "content": "p-001"}


def test_failed_signup_fires_no_event(page, site_url):
    submit(page, site_url, 500)
    assert events(page, "generate_lead") == 0
    assert page.locator("button[type=submit]").is_enabled()
