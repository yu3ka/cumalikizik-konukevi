"""Run with: python3 -m unittest discover -s tests -v

Uses the existing Python Playwright installation and installed Chrome.
The server binds only to localhost; no forms or messages leave the test site.
"""
from datetime import date, datetime, timedelta, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread
import unittest

from playwright.sync_api import sync_playwright, expect


ROOT = Path(__file__).resolve().parents[1]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class WebsiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}/'
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(channel='chrome', headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.contexts = []

    def tearDown(self):
        for context in self.contexts:
            context.close()

    def new_page(self, width=1440, **options):
        context = self.browser.new_context(viewport={'width': width, 'height': 900}, **options)
        self.contexts.append(context)
        page = context.new_page()
        page.set_default_timeout(10000)
        page.goto(self.url, wait_until='domcontentloaded')
        if options.get('java_script_enabled', True):
            page.wait_for_function("document.documentElement.classList.contains('js-menu')")
            expect(page.locator('#booking-form button')).to_be_enabled()
        return page

    def test_responsive_layout_in_both_languages(self):
        page = self.new_page(reduced_motion='reduce')
        for language in ['tr', 'en']:
            page.locator(f'[data-lang="{language}"]').click()
            for width in [320, 360, 390, 639, 640, 767, 768, 899, 900, 999, 1000, 1024, 1100, 1101, 1280, 1440, 1920]:
                with self.subTest(language=language, width=width):
                    page.set_viewport_size({'width': width, 'height': 900})
                    page.wait_for_timeout(50)
                    geometry = page.evaluate("""() => ({
                      width: innerWidth,
                      scrollWidth: document.documentElement.scrollWidth,
                      overflow: [...document.querySelectorAll('body *')].filter(el => {
                        if (el.closest('svg,[aria-hidden="true"],.hero-art') || el.classList.contains('skip-link')) return false;
                        const style = getComputedStyle(el), rect = el.getBoundingClientRect();
                        return style.visibility !== 'hidden' && style.display !== 'none' && rect.width > 0 &&
                          (rect.left < -1 || rect.right > innerWidth + 1);
                      }).map(el => `${el.tagName}.${el.className}`),
                      rooms: [...document.querySelectorAll('.room')].map(el => el.getBoundingClientRect().width)
                    })""")
                    self.assertLessEqual(geometry['scrollWidth'], width + 1)
                    self.assertEqual(geometry['overflow'], [], geometry)
                    self.assertLess(max(geometry['rooms']) - min(geometry['rooms']), 1)

    def test_mobile_menu_keyboard_escape_and_outside_click(self):
        page = self.new_page(width=390)
        toggle = page.locator('.menu-toggle')
        menu = page.locator('#primary-menu')
        self.assertTrue(menu.evaluate('(el) => el.inert'))
        toggle.focus()
        page.keyboard.press('Enter')
        expect(toggle).to_have_attribute('aria-expanded', 'true')
        page.keyboard.press('Tab')
        expect(page.get_by_role('link', name='Odalar', exact=True)).to_be_focused()
        page.keyboard.press('Shift+Tab')
        expect(toggle).to_be_focused()
        page.keyboard.press('Escape')
        expect(toggle).to_have_attribute('aria-expanded', 'false')
        expect(toggle).to_be_focused()
        page.keyboard.press('ArrowDown')
        expect(page.get_by_role('link', name='Odalar', exact=True)).to_be_focused()
        page.mouse.click(4, 700)
        expect(toggle).to_have_attribute('aria-expanded', 'false')
        toggle.click()
        page.set_viewport_size({'width': 1440, 'height': 900})
        self.assertFalse(menu.evaluate('(el) => el.inert'))
        expect(page.get_by_role('link', name='Odalar', exact=True)).to_be_visible()

    def test_text_at_200_percent_reflows_without_clipping(self):
        page = self.new_page(reduced_motion='reduce')
        page.evaluate("document.documentElement.style.fontSize = '200%'")
        for width in [320, 390, 768, 1440]:
            with self.subTest(width=width):
                page.set_viewport_size({'width': width, 'height': 900})
                page.wait_for_timeout(50)
                self.assertLessEqual(page.evaluate('document.documentElement.scrollWidth'), width + 1)

    def test_village_guide_opens_with_keyboard_and_map_has_a_destination(self):
        page = self.new_page(width=390, reduced_motion='reduce')
        expect(page.locator('.guide-story')).to_have_count(3)
        for story in page.locator('.guide-story').all():
            story.locator('summary').focus()
            page.keyboard.press('Enter')
            expect(story).to_have_attribute('open', '')
            expect(story.locator('.story-content')).to_be_visible()
            page.keyboard.press('Enter')
            self.assertIsNone(story.get_attribute('open'))
        self.assertIn('google.com/maps/search/', page.locator('.location-card').get_attribute('href'))
        image = page.locator('.location-art img').bounding_box()
        caption = page.locator('.location-card strong').bounding_box()
        self.assertLessEqual(image['y'] + image['height'], caption['y'])

    def test_room_banner_and_guide_columns_stay_proportional(self):
        page = self.new_page(reduced_motion='reduce')
        for language in ['tr', 'en']:
            page.locator(f'[data-lang="{language}"]').click()
            for width in [320, 390, 640, 768, 1024, 1440]:
                with self.subTest(language=language, width=width):
                    page.set_viewport_size({'width': width, 'height': 900})
                    geometry = page.evaluate("""() => {
                      const rect = selector => { const r = document.querySelector(selector).getBoundingClientRect(); return {x:r.x, y:r.y, w:r.width, h:r.height}; };
                      return {rooms:rect('.rooms'), card:rect('.room'), banner:rect('.rooms-inquiry'), art:rect('.room-art'), stories:rect('.guide-stories'), sidebar:rect('.guide-sidebar')};
                    }""")
                    self.assertAlmostEqual(geometry['rooms']['w'], geometry['banner']['w'], delta=1)
                    self.assertAlmostEqual(geometry['rooms']['x'], geometry['banner']['x'], delta=1)
                    self.assertLess(geometry['banner']['h'], geometry['card']['h'] * .55)
                    self.assertAlmostEqual(geometry['art']['w'] / geometry['art']['h'], 400 / 260, delta=.001)
                    if width >= 768:
                        self.assertLess(abs(geometry['stories']['h'] - geometry['sidebar']['h']), 64)

    def test_anchor_scroll_focus_active_section_and_return(self):
        page = self.new_page(width=390, reduced_motion='reduce')
        history_length = page.evaluate('history.length')
        page.locator('.menu-toggle').click()
        page.get_by_role('link', name='Kahvaltı', exact=True).click()
        expect(page).to_have_url(self.url)
        expect(page.locator('#kahvalti')).to_be_focused()
        expect(page.locator('a[href="#kahvalti"]')).to_have_attribute('aria-current', 'location')
        top = page.locator('#kahvalti').bounding_box()['y']
        header_bottom = page.locator('#nav').bounding_box()['height']
        self.assertGreaterEqual(top, header_bottom)
        expect(page.locator('.back-top')).to_have_attribute('aria-hidden', 'false')
        page.locator('.back-top').click()
        self.assertLess(page.evaluate('scrollY'), 10)
        expect(page.locator('#top')).to_be_focused()
        expect(page).to_have_url(self.url)
        self.assertEqual(page.evaluate('history.length'), history_length)
        page.goto(self.url + '?lang=en#odalar', wait_until='networkidle')
        expect(page).to_have_url(self.url + '?lang=en')
        expect(page.locator('#odalar')).to_be_focused()
        expect(page.locator('html')).to_have_attribute('lang', 'en')
        history_length = page.evaluate('history.length')
        page.locator('.contact .btn').click()
        expect(page.locator('#rezervasyon')).to_be_focused()
        expect(page).to_have_url(self.url + '?lang=en')
        self.assertEqual(page.evaluate('history.length'), history_length)
        page.evaluate("location.hash = '#gezi'")
        expect(page).to_have_url(self.url + '?lang=en')

    def test_hover_still_moves_revealed_card(self):
        page = self.new_page()
        room = page.locator('.room').first
        room.scroll_into_view_if_needed()
        page.wait_for_function("getComputedStyle(document.querySelector('.room')).opacity === '1'")
        page.mouse.move(0, 0)
        before = room.evaluate('(el) => getComputedStyle(el).transform')
        room.hover()
        page.wait_for_timeout(350)
        after = room.evaluate('(el) => getComputedStyle(el).transform')
        self.assertNotEqual(before, after)
        self.assertNotEqual(after, 'none')

    def test_original_ambient_motion_is_preserved(self):
        original = self.new_page()
        original.goto(self.url + 'docs/onceki-surum/', wait_until='domcontentloaded')
        current = self.new_page()
        for seconds in [0, .4, 2.6 / 3, 1.3, 2.6 * 2 / 3, 2.599]:
            matrices = []
            for page, legacy in [(original, True), (current, False)]:
                matrices.append(page.evaluate("""async ({seconds, legacy}) => {
                  const flame = legacy ? document.querySelector('animateTransform').parentElement : document.querySelector('.flame');
                  const svg = flame.ownerSVGElement;
                  if (legacy) { svg.pauseAnimations(); svg.setCurrentTime(seconds); }
                  else { const animation = flame.getAnimations()[0]; animation.pause(); animation.currentTime = seconds * 1000; }
                  await new Promise(requestAnimationFrame);
                  const matrix = svg.getScreenCTM().inverse().multiply(flame.getScreenCTM());
                  return [matrix.a, matrix.b, matrix.c, matrix.d, matrix.e, matrix.f];
                }""", {'seconds': seconds, 'legacy': legacy}))
            for old, new in zip(*matrices):
                self.assertAlmostEqual(old, new, delta=.001)
        for seconds in [0, 4.5, 9]:
            styles = []
            for page in [original, current]:
                styles.append(page.locator('.moon').evaluate("""async (moon, seconds) => {
                  const animation = moon.getAnimations()[0];
                  animation.pause(); animation.currentTime = seconds * 1000;
                  await new Promise(requestAnimationFrame);
                  const style = getComputedStyle(moon);
                  return { transform: style.transform, glow: style.boxShadow };
                }""", seconds))
            self.assertEqual(*styles)

    def test_primary_button_contrast_and_footer_interaction_states(self):
        def contrast(foreground, background):
            def luminance(color):
                channels = [float(n) / 255 for n in re.findall(r'[\d.]+', color)[:3]]
                linear = [n / 12.92 if n <= .04045 else ((n + .055) / 1.055) ** 2.4 for n in channels]
                return sum(a * b for a, b in zip(linear, [.2126, .7152, .0722]))
            low, high = sorted([luminance(foreground), luminance(background)])
            return (high + .05) / (low + .05)

        for width in [390, 1440]:
            page = self.new_page(width=width, reduced_motion='reduce')
            for button in page.locator('.btn-primary').all():
                colors = button.evaluate('(el) => ({fg:getComputedStyle(el).color,bg:getComputedStyle(el).backgroundColor})')
                self.assertGreaterEqual(contrast(colors['fg'], colors['bg']), 7)
            button = page.locator('.contact .btn-primary')
            button.scroll_into_view_if_needed()
            for state in ['normal', 'hover', 'focus', 'pressed']:
                with self.subTest(width=width, state=state):
                    page.mouse.move(0, 0)
                    button.evaluate('(el) => el.blur()')
                    if state in ['hover', 'pressed']:
                        button.hover()
                    if state == 'focus':
                        page.keyboard.press('Tab')
                        button.focus()
                        self.assertTrue(button.evaluate('(el) => el.matches(":focus-visible")'))
                    if state == 'pressed':
                        page.mouse.down()
                    try:
                        colors = button.evaluate("""el => {
                          const style = getComputedStyle(el), label = getComputedStyle(el.querySelector('span')), icon = getComputedStyle(el.querySelector('.icon'));
                          const r = el.getBoundingClientRect(), hit = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
                          return {fg:label.color, bg:style.backgroundColor, icon:icon.stroke, hittable:el === hit || el.contains(hit)};
                        }""")
                        self.assertGreaterEqual(contrast(colors['fg'], colors['bg']), 7)
                        self.assertGreaterEqual(contrast(colors['icon'], colors['bg']), 7)
                        self.assertTrue(colors['hittable'])
                    finally:
                        if state == 'pressed':
                            page.mouse.move(0, 0)
                            page.mouse.up()
            button.click()
            expect(page.locator('#rezervasyon')).to_be_focused()

    def test_motion_pause_and_system_reduced_motion(self):
        page = self.new_page()
        page.get_by_role('button', name='Hareketi durdur').click()
        expect(page.locator('.motion-toggle')).to_have_attribute('aria-pressed', 'true')
        self.assertEqual(page.locator('.moon').evaluate('(el) => getComputedStyle(el).animationPlayState'), 'paused')
        self.assertEqual(page.locator('.flame').evaluate('(el) => getComputedStyle(el).animationPlayState'), 'paused')
        self.assertEqual(page.locator('animate,animateTransform').count(), 0)
        self.assertEqual(page.locator('.reveal:not(.in)').count(), 0)
        page.get_by_role('button', name='Hareketi başlat').click()
        expect(page.locator('.motion-toggle')).to_have_attribute('aria-pressed', 'false')
        reduced = self.new_page(width=390, reduced_motion='reduce')
        expect(reduced.locator('.motion-toggle')).not_to_be_visible()
        self.assertEqual(reduced.locator('.moon').evaluate('(el) => getComputedStyle(el).animationName'), 'none')
        self.assertEqual(reduced.locator('.flame').evaluate('(el) => getComputedStyle(el).animationName'), 'none')
        self.assertEqual(reduced.evaluate('getComputedStyle(document.documentElement).scrollBehavior'), 'auto')
        self.assertEqual(reduced.locator('.room').first.evaluate('(el) => getComputedStyle(el).opacity'), '1')

    def test_form_validation_feedback_and_no_network_submission(self):
        page = self.new_page(reduced_motion='reduce')
        posts = []
        page.on('request', lambda request: posts.append(request.url) if request.method == 'POST' else None)
        submit = page.locator('#booking-form button')
        submit.click()
        expect(page.locator('#in')).to_be_focused()
        expect(page.locator('#in-error')).to_be_visible()
        expect(page.locator('#out-error')).to_be_visible()
        today = date.fromisoformat(page.locator('#in').get_attribute('min'))
        arrival = (today + timedelta(days=2)).isoformat()
        page.locator('#in').fill(arrival)
        page.locator('#out').fill(arrival)
        submit.click()
        expect(page.locator('#out')).to_have_attribute('aria-invalid', 'true')
        expect(page.locator('#booking-result')).not_to_be_visible()
        page.locator('#out').fill((today + timedelta(days=5)).isoformat())
        page.locator('#guests').select_option('3')
        submit.click()
        expect(page.locator('#booking-result')).to_be_visible()
        expect(page.locator('.booking-summary')).to_contain_text('3 gece · 3 kişi')
        expect(page.locator('#booking-result')).to_contain_text('Seçiminiz gönderilmedi')
        page.locator('[data-lang="en"]').click()
        expect(page.locator('.booking-summary')).to_contain_text('3 nights · 3 guests')
        expect(page.locator('#booking-result')).to_contain_text('has not been sent')
        page.locator('#out').fill((today + timedelta(days=6)).isoformat())
        expect(page.locator('#booking-result')).not_to_be_visible()
        self.assertEqual(posts, [])

    def test_translation_preserves_markup_and_survives_reload(self):
        page = self.new_page(width=390)
        original = page.locator('h1').inner_text()
        icons = page.locator('svg.icon').count()
        page.locator('[data-lang="en"]').click()
        expect(page.locator('html')).to_have_attribute('lang', 'en')
        expect(page).to_have_title('Cumalıkızık Guesthouse · Stay in a historic village')
        expect(page.locator('.menu-toggle')).to_have_attribute('aria-label', 'Open menu')
        self.assertEqual(page.locator('svg.icon').count(), icons)
        self.assertNotIn('Misafir yorumu', page.locator('.quote-sm').evaluate('(el) => el.firstChild.textContent'))
        page.reload(wait_until='domcontentloaded')
        expect(page.locator('html')).to_have_attribute('lang', 'en')
        page.locator('[data-lang="tr"]').click()
        self.assertEqual(page.locator('h1').inner_text(), original)
        self.assertEqual(page.locator('svg.icon').count(), icons)

    def test_date_minimum_uses_local_day_instead_of_utc(self):
        context = self.browser.new_context(timezone_id='Pacific/Kiritimati')
        self.contexts.append(context)
        page = context.new_page()
        page.clock.install(time=datetime(2026, 12, 20, 23, 30, tzinfo=timezone.utc))
        page.goto(self.url, wait_until='domcontentloaded')
        expect(page.locator('#in')).to_have_attribute('min', '2026-12-21')
        expect(page.locator('#out')).to_have_attribute('min', '2026-12-22')

    def test_without_javascript_content_and_navigation_remain_available(self):
        page = self.new_page(width=320, java_script_enabled=False)
        expect(page.get_by_role('link', name='Odalar', exact=True)).to_be_visible()
        self.assertEqual(page.locator('.room').first.evaluate('(el) => getComputedStyle(el).opacity'), '1')
        expect(page.locator('#booking-form button')).to_be_disabled()
        expect(page.locator('.motion-toggle')).not_to_be_visible()

    def test_no_runtime_errors_and_keyboard_skip_link(self):
        page = self.new_page(width=390)
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.reload(wait_until='networkidle')
        page.keyboard.press('Tab')
        expect(page.get_by_role('link', name='İçeriğe geç')).to_be_focused()
        page.keyboard.press('Enter')
        expect(page.locator('#main')).to_be_focused()
        expect(page).to_have_url(self.url)
        self.assertEqual(errors, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
