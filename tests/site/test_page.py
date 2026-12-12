"""A-1.1."""


def test_page_sections(page, site_url):
    page.goto(site_url)
    assert page.locator("h1").inner_text().strip()
    form = page.locator("form#signup")
    assert form.count() == 1
    assert form.locator("input[type=email][name=email_address][required]").count() == 1
    assert "privacy note" in form.locator(".consent").inner_text()
    assert page.locator("a[href='privacy.html']").count() >= 1


def test_privacy_page(page, site_url):
    page.goto(site_url + "privacy.html")
    text = page.locator("main").inner_text()
    assert "email address" in text and "Kit" in text and "Google Analytics" in text
