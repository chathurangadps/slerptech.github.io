"""Check site layouts without contacting any production services."""
from pathlib import Path
from time import sleep
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from xml.etree import ElementTree
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("/tmp/slerptech-responsive")
OUT.mkdir(exist_ok=True)
BASE = "http://127.0.0.1:8765"
server = ThreadingHTTPServer(("127.0.0.1", 8765), lambda *a, **kw: SimpleHTTPRequestHandler(*a, directory=str(ROOT), **kw))
Thread(target=server.serve_forever, daemon=True).start()
urls = [urlsplit(x.text).path for x in ElementTree.parse(ROOT/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
assert len(urls) == len(set(urls)) and len(urls) >= 24
NEW_GUIDES = {"/resources/enterprise-disaster-recovery-business-continuity/": "Enterprise Disaster Recovery & Business Continuity", "/resources/ransomware-protection-secure-backup-strategy/": "Ransomware Protection & Secure Backup Strategy", "/resources/zero-trust-secure-enterprise-access/": "Zero Trust Architecture & Secure Enterprise Access", "/resources/database-high-availability-automated-failover/": "Database High Availability & Automated Failover", "/resources/centralized-logging-security-incident-monitoring/": "Centralized Logging & Security Incident Monitoring"}
assert set(NEW_GUIDES).issubset(urls)
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width, height in ((1440, 900), (768, 1024), (390, 844)):
            context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
            # Reject every non-local request (including the production inquiry API).
            context.route("**/*", lambda r: r.continue_() if r.request.url.startswith(BASE+"/") else r.abort())
            page = context.new_page()
            errors, failures = [], []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("response", lambda r: failures.append((r.status, r.url)) if r.status >= 400 else None)
            for path in urls:
                response = page.goto(BASE + path, wait_until="networkidle")
                assert response and response.ok, (path, response.status)
                assert page.locator("h1").count() == 1, path
                assert page.locator("h1").is_visible(), path
                assert page.locator(".brand img").evaluate("(i) => i.complete && i.naturalWidth > 0"), path
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, path, "horizontal overflow")
                assert page.locator("link[rel=canonical]").get_attribute("href") == "https://slerptech.com" + path, path
                assert page.locator("meta[name=description]").get_attribute("content"), path
                assert page.locator("meta[name=robots]").get_attribute("content").startswith("index, follow"), path
                assert page.evaluate("""() => [...document.querySelectorAll('script[type="application/ld+json"]')].length > 0 && [...document.querySelectorAll('script[type="application/ld+json"]')].every(s => Boolean(JSON.parse(s.textContent)))"""), path
                if path in ("/", "/services/", "/services/erp-support/"):
                    for new_path in ("/services/erp-support-portal/", "/services/infrastructure-monitoring/"):
                        assert page.locator(f'a[href="{new_path}"]').count() > 0, (path, new_path)
                if path == "/services/erp-support-portal/":
                    assert page.locator('a[href="https://support.slerptech.com/"]').is_visible(), path
                if path in ("/", "/resources/", "/services/erp-security-assessment/", "/services/infrastructure-monitoring/"):
                    assert page.locator('a[href="/resources/erp-security-hardening-checklist/"]').count() > 0, path
                if path == "/resources/erp-security-hardening-checklist/":
                    assert page.locator("h1").inner_text().startswith("ERP Security Hardening Checklist"), path
                    assert page.locator('a[href="/services/erp-security-assessment/"]').count() > 0, path
                if path in ("/", "/resources/", "/services/erp-integration/", "/services/erp-security-assessment/", "/resources/erp-security-hardening-checklist/"):
                    assert page.locator('a[href="/resources/keycloak-centralized-identity-access-management/"]').count() > 0, path
                if path == "/resources/keycloak-centralized-identity-access-management/":
                    assert page.locator("h1").inner_text() == "Enterprise Identity & Access Management", path
                    assert "powered by Keycloak" in page.locator(".hero-description").inner_text(), path
                    assert page.locator('a[href="/#contact"]').count() > 0, path
                if path in ("/", "/resources/"):
                    for guide_path in NEW_GUIDES:
                        assert page.locator(f'a[href="{guide_path}"]').count() > 0, (path, guide_path)
                if path in NEW_GUIDES:
                    assert page.locator("h1").inner_text() == NEW_GUIDES[path], path
                    assert page.title().endswith(" | SLERPTECH"), path
                    assert page.locator('a[href="/#contact"]').count() > 0, path
                    assert page.evaluate("""() => JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)['@graph'].some(x => x['@type'] === 'Article' && x.headline === document.querySelector('h1').textContent)"""), path
                if path == "/":
                    assert "ADempiere & iDempiere ERP" in page.locator("h1").inner_text()
                    assert page.locator("#services .service-grid > article").count() == 7
                    assert page.locator("#enterprise-solutions .enterprise-card h3").all_inner_texts() == ["Security & Identity", "Cloud & Resilience", "Managed IT Operations"]
                    for guide_path in NEW_GUIDES:
                        assert page.locator(f'#enterprise-solutions a[href="{guide_path}"]').count() == 1, guide_path
                    for anchor in ("services", "enterprise-solutions", "enterprise-security", "enterprise-resilience", "enterprise-operations", "idempiere", "migration", "erp", "crm", "scm", "ai", "agentic-ai", "why-slerptech", "approach", "contact"):
                        assert page.locator(f"#{anchor}").count() == 1, anchor
                    assert page.locator("#contact #inquiry-form").count() == 1
                    assert page.locator("#contact #inquiry-form button[type=submit]").is_visible()
                    assert page.locator("#enterprise-solutions a[href='/resources/']").count() == 1
                    assert page.title() == "ADempiere & iDempiere ERP & Enterprise Solutions | SLERPTECH"
                nav = page.locator("#main-navigation")
                assert nav.locator(".nav-disclosure > summary").all_inner_texts() == ["ERP Services", "Enterprise Solutions", "About Us"], path
                assert nav.locator(".nav-contact").inner_text().startswith("Let’s Discuss Your Project"), path
                assert nav.locator('a[href="/resources/"]').count() >= 1, path
                assert not nav.locator(".nav-disclosure[open]").count(), path
                name = path.strip("/").replace("/", "-") or "home"
                page.screenshot(path=str(OUT / f"{width}-{name}.png"), full_page=True)
                if path == "/":
                    page.locator("#enterprise-solutions").screenshot(path=str(OUT / f"{width}-homepage-enterprise.png"))
                    page.evaluate("window.scrollTo(0, 0)")
                if width <= 1280:
                    toggle = page.locator(".menu-toggle")
                    assert toggle.is_visible(), (width, path)
                    assert not page.locator("#main-navigation").is_visible(), path
                    toggle.click()
                    assert toggle.get_attribute("aria-expanded") == "true", path
                    assert page.locator("#main-navigation").is_visible(), path
                    erp = nav.locator(".nav-disclosure--erp")
                    erp.locator("summary").click()
                    assert erp.locator(".nav-panel").is_visible(), path
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, path, "open mobile menu overflow")
                    erp.locator('a[href="/services/"]').click()
                    page.wait_for_url(BASE + "/services/")
                    assert not page.locator("#main-navigation").is_visible()
                else:
                    assert page.locator("#main-navigation").is_visible(), path
                    assert not page.locator(".menu-toggle").is_visible(), path
                    enterprise = nav.locator(".nav-disclosure--enterprise")
                    enterprise.locator("summary").click()
                    assert enterprise.locator(".nav-panel").is_visible(), path
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width, path, "desktop mega menu overflow")
                    page.keyboard.press("Escape")
                    assert not enterprise.locator(".nav-panel").is_visible(), path
                print(f"PASS {width}px {path}")
            assert not errors, errors
            assert not failures, failures
            context.close()
        # Exercise both mega menus, keyboard interaction, click-away, and responsive breakpoints.
        for width, height in ((1440,900), (1281,900), (1280,800), (768,1024), (390,844), (320,700)):
            context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
            page = context.new_page()
            page.goto(BASE + "/", wait_until="networkidle")
            toggle = page.locator(".menu-toggle")
            nav = page.locator("#main-navigation")
            if width <= 1280:
                toggle.click()
            erp = nav.locator(".nav-disclosure--erp")
            enterprise = nav.locator(".nav-disclosure--enterprise")
            about = nav.locator(".nav-disclosure--about")
            for disclosure, label in ((erp, "erp"), (enterprise, "enterprise"), (about, "about")):
                summary = disclosure.locator("summary")
                summary.focus()
                page.keyboard.press("Enter")
                assert disclosure.locator(".nav-panel").is_visible(), (width,label)
                assert nav.locator(".nav-disclosure[open]").count() == 1, (width,label)
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), (width,label)
                assert disclosure.locator(".nav-panel a").first.is_visible(), (width,label)
                if width > 1280:
                    rect = disclosure.locator(".nav-panel").bounding_box()
                    assert rect and rect["x"] >= 0 and rect["x"] + rect["width"] <= width + 1, (width,label,rect)
                page.screenshot(path=str(OUT / f"menu-{width}-{label}.png"))
            page.keyboard.press("Escape")
            assert not about.locator(".nav-panel").is_visible(), width
            assert about.locator("summary").evaluate("(e) => e === document.activeElement"), width
            enterprise.locator("summary").click()
            assert enterprise.locator(".nav-panel").is_visible(), width
            enterprise.locator('a[href="/resources/zero-trust-secure-enterprise-access/"]').click()
            page.wait_for_url(BASE + "/resources/zero-trust-secure-enterprise-access/")
            assert page.locator("h1").inner_text() == NEW_GUIDES["/resources/zero-trust-secure-enterprise-access/"]
            if width <= 1280:
                assert not nav.is_visible(), width
                toggle.click()
            enterprise.locator("summary").click()
            page.locator(".brand").click()
            page.wait_for_url(BASE + "/")
            assert not nav.locator(".nav-disclosure[open]").count(), width
            if width <= 1280:
                toggle.click()
                page.keyboard.press("Escape")
                assert not nav.is_visible(), width
            print(f"PASS mega menu keyboard, navigation and overflow at {width}px")
            context.close()
        # Reproduce the first-render menu shift by intentionally delaying navigation.js.
        context = browser.new_context(viewport={"width": 390, "height": 844})
        context.route("**/navigation.js*", lambda r: (sleep(1), r.continue_()))
        page = context.new_page()
        page.add_init_script("""window.__initialCLS = 0;
          new PerformanceObserver(list => {
            for (const e of list.getEntries()) if (!e.hadRecentInput) window.__initialCLS += e.value;
          }).observe({type:'layout-shift', buffered:true});""")
        for path in ("/", "/services/", "/services/idempiere-consulting/", "/services/erp-support-portal/", "/services/infrastructure-monitoring/", "/resources/erp-security-hardening-checklist/", "/resources/keycloak-centralized-identity-access-management/", *NEW_GUIDES):
            page.goto(BASE + path, wait_until="networkidle")
            page.wait_for_timeout(500)
            cls = page.evaluate("window.__initialCLS")
            assert cls <= 0.1, (path, "initial layout shift", cls)
            print(f"PASS delayed mobile navigation CLS {path}: {cls:.4f}")
        context.close()
        context = browser.new_context(viewport={"width":390, "height":844}, java_script_enabled=False)
        page = context.new_page()
        page.goto(BASE + "/services/")
        assert page.locator("#main-navigation").is_visible(), "No-JavaScript navigation fallback"
        page.locator(".nav-disclosure--enterprise summary").click()
        assert page.locator('.nav-disclosure--enterprise a[href="/services/infrastructure-monitoring/"]').is_visible(), "Native details fallback"
        context.close()
        print("PASS no-JavaScript navigation fallback")
        browser.close()
finally:
    server.shutdown()
print(f"PASS: {len(urls)} URLs at all three viewport widths, images, navigation, canonical URLs, no horizontal overflow or browser errors.")
