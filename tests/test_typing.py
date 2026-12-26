"""Check live browser shaping, including script boundaries invisible to hb-shape."""

from base64 import b64encode
from os import getenv

from playwright.sync_api import sync_playwright

from maa4zoek3 import ROOT


def check_rack(page, hand):
    # A frame painted on top of the rack looks identical for every input.
    # Require visible ivory tile faces in the lower third before selection.
    png = b64encode(hand.screenshot()).decode()
    ivory = page.evaluate(
        """async data => {
          const image = new Image();
          image.src = "data:image/png;base64," + data;
          await image.decode();
          const ctx = document.createElement("canvas").getContext("2d");
          ctx.drawImage(image, 0, 0, 300, 150);
          const pixels = ctx.getImageData(0, 100, 300, 50).data;
          let count = 0;
          for (let i = 0; i < pixels.length; i += 4) {
            if (pixels[i] > 220 && pixels[i+1] > 215 && pixels[i+2] > 190) count++;
          }
          return count;
        }""",
        png,
    )
    assert ivory > 500, f"Missing tiles in unselected rack ({ivory} ivory pixels)"


def check_typing(page):
    page.goto((ROOT / "index.html").as_uri())
    page.evaluate('document.fonts.load("40px maa4zoek3")')
    # Exclude the page's textured backdrop from exact pixel comparisons.
    page.add_style_tag(content=".table { background: #054434 }")
    hand = page.locator("#hand")
    source = page.locator("#entry")
    awards = page.locator("#awards")

    assert page.locator("#helper").is_visible()
    assert awards.is_hidden()
    page.click("#example")
    assert awards.is_visible()
    sample = source.input_value()
    assert sample.endswith("發發") and "摸" not in sample
    # Two matching patterns and one total. HarfBuzz checks exact values.
    expected_width = awards.bounding_box()["width"]
    assert (
        abs(
            expected_width
            - 3
            * awards.evaluate("e => parseFloat(getComputedStyle(e).fontSize)")
            * 0.744
        )
        < 1
    )

    # Editing either field must add and remove the result immediately.
    for field in (source, hand):
        field.fill(sample[:-1])
        assert awards.is_hidden()
        field.press("End")
        page.keyboard.insert_text("發")
        assert awards.bounding_box()["width"] == expected_width
        page.keyboard.insert_text("東")
        assert awards.is_hidden()
        field.press("Backspace")
        assert awards.is_visible()
        field.fill(sample[:-1] + "東")
        assert awards.is_hidden()
        field.fill(sample[:-1] + "摸發")
        assert awards.is_visible()

    source.fill("一萬二筒三索中")
    reference = hand.screenshot()
    source.fill("中三索二筒一萬")
    assert hand.screenshot() != reference
    page.click("#sort")
    assert source.input_value() == "中三索二筒一萬排牌"
    assert hand.screenshot() == reference
    page.click("#sort")
    assert source.input_value() == "中三索二筒一萬"
    source.fill("R 3s 2p 1m")
    page.click("#sort")
    assert source.input_value() == "R 3s 2p 1m sort"
    assert hand.screenshot() == reference

    warning = page.locator("#diagnosis")
    over = "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green R R R"
    source.fill(over)
    assert warning.is_visible() and awards.is_hidden()
    # The warning is one stamp. A stale font can render the whole rack here.
    assert warning.evaluate(
        "e => e.scrollWidth <= parseFloat(getComputedStyle(e).fontSize)"
    )
    stamped = hand.screenshot()
    page.click("#free")
    assert warning.is_hidden() and source.input_value() == over
    assert hand.screenshot() != stamped
    page.click("#free")
    assert warning.is_visible() and source.input_value() == over
    source.fill("一萬二萬三萬")
    assert warning.is_hidden()
    page.click('.modes button:has-text("計番")')
    assert source.input_value() == "一萬二萬三萬計番"
    assert warning.is_visible() and awards.is_hidden()

    page.click("#clear")
    page.keyboard.type("10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green green")
    assert awards.bounding_box()["width"] == expected_width
    for prefix, keys, suffix, expected in [
        ("一萬二萬三萬三筒四筒五筒一索二索", "3s", "中中中發發", sample),
        ("一萬", "3s10k20k", "", "一萬三索一萬二萬"),
        ("發 ", "3s 20k 10k", "", "發三索二萬一萬"),
        ("一萬", "3s10k20k", "紅中發財白板", "一萬三索一萬二萬中發白"),
        ("", "10k20k30k40k50k60k70k80k90k", "", "一萬二萬三萬四萬五萬六萬七萬八萬九萬"),
        ("", "S south", "", "南南"),
        (
            "",
            "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green draw green",
            "",
            "一萬二萬三萬三筒四筒五筒一索二索三索中中中發摸發",
        ),
    ]:
        page.click("#clear")
        hand.fill(prefix + suffix)
        hand.evaluate("(el, i) => el.setSelectionRange(i, i)", len(prefix))
        # Pasting the full string misses Chromium's incremental shaping bug.
        page.keyboard.type(keys)
        assert source.input_value() == prefix + keys + suffix
        actual = hand.screenshot()
        page.click("#clear")
        hand.fill(expected)
        assert actual == hand.screenshot(), (prefix, keys, suffix)

    wind = "1m 2m 3m 3p 4p 5p 1s 2s 3s E E E G G"
    source.fill("min3 seatE roundE " + wind)
    assert awards.is_visible()
    wind_width = awards.bounding_box()["width"]
    assert abs(wind_width - 4 * expected_width / 3) < 1
    source.fill("三番起糊東位東圈一萬二萬三萬三筒四筒五筒一索二索三索東東東發發")
    assert awards.bounding_box()["width"] == wind_width
    source.fill("min3 " + wind)
    assert abs(awards.bounding_box()["width"] - wind_width / 2) < 1

    # Same font file, different line metrics. Check actual ink, including
    # Chromium's incremental word shaping when moves are separated by spaces.
    source.fill("#088423#")
    assert page.locator("#playground .cloth").count() == 0
    source.fill("#088423#開枱")
    assert page.locator("#playground .cloth").is_visible()
    source.fill("開枱033摸打一萬")
    page.evaluate("document.fonts.ready")
    board_height = hand.bounding_box()["height"]
    assert hand.evaluate("e => getComputedStyle(e).fontVariationSettings") == '"MODE" 1'
    check_rack(page, hand)
    before = source.input_value()
    page.click("#game")
    assert 100 < hand.bounding_box()["height"] < board_height
    assert (
        hand.evaluate("e => getComputedStyle(e).fontVariationSettings") == '"MODE" 0.5'
    )
    check_rack(page, hand)
    assert source.input_value() == before
    page.click("#game")
    assert hand.bounding_box()["height"] == board_height
    hand.focus()
    # Keep fractional edges inside the viewport for the pixel comparison.
    hand.evaluate("e => e.scrollIntoView({block: 'center'})")
    board = hand.screenshot()
    page.click("#sort")
    assert source.input_value() == "開枱033摸打一萬排牌"
    assert hand.screenshot() != board
    assert page.locator('.hint button:has-text("南碰")').is_visible()
    page.click("#sort")
    hand.focus()
    assert hand.screenshot() == board
    sort = page.locator("#sort")
    for ordered, original in (
        ("開枱033摸打一萬排牌南碰返去", "開枱033摸打一萬南碰返去"),
        ("play033 d x1m sort sp u", "play033 d x1m sp u"),
        ("play033 d x1m so rt x 1m u", "play033 d x1m x 1m u"),
        ("play033dx1msort", "play033dx1m"),
        ("roundE play033dx1mospux1mu", "roundE play033dx1mspux1mu"),
        ("play033 d x1m o sort u", "play033 d x1m sort u"),
    ):
        source.fill(ordered)
        assert sort.get_attribute("aria-pressed") == "true", ordered
        assert hand.screenshot() != board, ordered
        sort.click()
        assert source.input_value() == original
        assert sort.get_attribute("aria-pressed") == "false", original
        hand.focus()
        assert hand.screenshot() == board, original
    for line in (
        "min3 cap8 roundE play033 d x1m",
        "三番起糊八番封頂東圈開枱033摸打一萬",
        "play033dx1m",
        "play033 d x1m",
    ):
        page.click("#clear")
        if line.isascii():
            page.keyboard.type(line)
        else:
            page.keyboard.insert_text(line)
        assert source.input_value() == line
        assert hand.screenshot() == board
        source.fill("1m2p3s")
        assert hand.input_value() == "1m2p3s"
        assert hand.bounding_box()["height"] < 200
        assert awards.is_hidden()

    assert page.locator("html").get_attribute("lang") == "zh-HK"
    page.click("#game")
    assert source.input_value() == "開枱033摸打一萬"
    page.click('.hint button:has-text("南碰")')
    assert source.input_value() == "開枱033摸打一萬南碰"
    assert page.locator("#hand.square").is_visible()
    page.click("#language")
    assert page.locator("#hand.square").is_visible()
    assert page.locator("html").get_attribute("lang") == "en"
    assert source.input_value() == "開枱033摸打一萬南碰"
    page.click("#clear")
    page.click("#game")
    assert source.input_value() == "play033 d x1m"
    page.keyboard.type(" sp")
    assert source.input_value() == "play033 d x1m sp"
    check_playground(page)
    page.goto((ROOT / "examples/record.html").as_uri())
    page.wait_for_selector("#patterns:not(:empty)")
    page.fill("#record", sample)
    assert page.locator("#patterns").is_visible()
    page.fill("#record", sample + "打發")
    assert page.locator("#patterns").is_hidden()
    page.fill("#record", sample + "打發摸發")
    assert page.locator("#patterns").is_visible()

    # After taking 四萬 with 二三萬, neither 一萬 nor 四萬 can be discarded.
    call = "一萬二萬三萬四萬五萬六萬七萬八萬九萬中中中東上四萬二萬三萬"
    page.fill("#record", call)
    choices = page.locator("#choices button").all_text_contents()
    assert "東" in choices and "一萬" not in choices and "四萬" not in choices
    page.fill("#record", call + "打一萬摸東")
    assert "cannot be played" in page.locator("#status").inner_text()
    assert page.locator("#patterns").is_hidden()


def check_playground(page):
    source = page.locator("#entry")
    page.click('#start a[href="#game-limits"]')
    page.wait_for_selector("#game-limits[open]")
    page.click("#watch")
    assert page.locator("#demo[open] video").is_visible()
    page.click("#demo a")
    assert page.locator("#demo").is_hidden()
    assert source.input_value() == "play033 d x1m sp x9p"
    assert not page.locator("#hand.square").is_visible()
    page.click('#start a[href="#styles"]')
    assert page.url.endswith("#styles")
    page.click('[data-style="Regular"]')
    assert source.input_value() == "R 3s 2p 1m sort"
    assert page.locator("#sort").get_attribute("aria-pressed") == "true"
    for style in ("Wide", "Board"):
        page.click(f'#styles [data-style="{style}"]')
        assert source.input_value() == "play033 d x1m sort"
        assert page.locator("#hand.square").is_visible() == (style == "Board")
        page.click('.hint button:has-text("Pung")')
        assert source.input_value() == "play033 d x1m sort sp"

    page.click('[data-play="play033 d x1m"]')
    page.click('.hint button:has-text("Pung")')
    page.click('.hint button:has-text("Discard")')
    assert source.input_value() == "play033 d x1m sp x9p"
    page.click('[aria-label="Reset"]')
    page.click('.hint button:has-text("Pass")')
    page.click('.hint button:has-text("Draw")')
    assert source.input_value() == "play033 d x1m pass d"

    check_keyboard(page, source)
    page.click('header nav a[href="#installation"]')
    install = page.locator("#installation")
    assert install.locator('a[download][href="fonts/maa4zoek3.ttf"]').is_visible()
    assert page.locator('header a[download][href="fonts/maa4zoek3.woff2"]').is_visible()
    install.locator('a[href="#web-font"]').click()
    page.wait_for_selector('#web-font[open] a[download][href="fonts/maa4zoek3.css"]')
    page.click("#linux summary")
    assert "fc-cache" in install.locator("#linux").inner_text()
    # The example should shape into three tiles, even in a narrow column.
    assert install.locator(".install-tiles").evaluate(
        "e => Math.abs(e.offsetWidth - 3 * 0.744 * parseFloat(getComputedStyle(e).fontSize)) < 1"
    )
    page.click('aside a[href="#scoring"]')
    page.wait_for_selector("#scoring")
    page.click('aside a[href="#tiles-and-hand-records"]')
    page.wait_for_selector("#tiles-and-hand-records[open] table")
    assert page.locator("#scoring").is_hidden()
    check_tile_key(page)
    page.click("#language")
    assert source.input_value() == "一萬二筒"
    assert (
        page.locator("#tiles-and-hand-records[open] summary").inner_text()
        == "牌名對照表"
    )
    check_tile_key(page)
    page.click('#start a[href="#installation"]')
    assert page.url.endswith("#installation")
    assert install.locator("h2").inner_text() == "安裝字體"
    assert page.evaluate("document.body.scrollWidth <= innerWidth")


def check_keyboard(page, source):
    toggle = page.get_by_role("button", name="Tile keyboard")
    assert toggle.get_attribute("aria-expanded") == "true"
    toggle.click()
    assert page.locator("#helper").is_hidden()
    toggle.click()
    keys = page.locator("#helper")

    def tap(*labels):
        for label in labels:
            if label.isascii():
                keys.get_by_role("button", name=label, exact=True).click()
            else:
                keys.get_by_title(label).click()

    source.fill("play033")
    tap("Draw", "一萬")
    assert source.input_value() == "play033 d x1m"
    tap("Pung", "South", "Dots", "九筒")
    assert source.input_value() == "play033 d x1m sp x9p"
    tap("Reveal", "Undo")
    assert source.input_value().endswith(" v u")

    source.fill("play088423")
    tap("Draw", "Honours", "中", "Win", "West", "Settle")
    assert source.input_value() == "play088423 d xR wwin b"

    source.fill("開枱033摸打一萬")
    tap("Kong", "Cancel", "Pass")
    assert source.input_value() == "開枱033摸打一萬過"

    source.fill("開枱198摸")
    tap("Kong", "Concealed kong", "Dots", "二筒")
    assert source.input_value() == "開枱198摸暗槓二筒"

    source.fill("play007 d x")
    tap("Characters", "五萬", "Chow", "四萬", "二萬", "三萬")
    assert source.input_value() == "play007 d x5m c4m2m3m"

    source.fill("1m")
    tap("Draw", "Honours", "發")
    assert source.input_value() == "1m draw green"
    tap("Chow", "Characters", "四萬", "二萬", "三萬")
    assert source.input_value().endswith(" chow 4m 2m 3m")

    page.click("#clear")
    tap("一萬", "Dots", "二筒")
    assert source.input_value() == "一萬二筒"


def check_tile_key(page):
    faces = page.locator("#tiles-and-hand-records td strong")
    assert set(faces.all_text_contents()) == set(
        page.evaluate("Object.keys(tileCodes).slice(0, 34)")
    )
    assert faces.evaluate_all(
        """tiles => tiles.every(tile => {
          const width = 0.744 * parseFloat(getComputedStyle(tile).fontSize);
          const wrapper = tile.closest(".scroll");
          return Math.abs(tile.offsetWidth - width) < 1 && wrapper.scrollWidth <= wrapper.clientWidth;
        })"""
    )
    assert (
        "10k" in page.locator("td:has(strong:text-is('一萬')) code").all_text_contents()
    )


def check_web_font(page):
    # Use the published snippets without the playground's CSS or scripts.
    page.goto((ROOT / "index.html").as_uri() + "#web-font")
    snippets = page.locator("#web-font[open] pre code")
    cantonese = snippets.all_text_contents()
    page.click("#language")
    for link, examples in (cantonese, snippets.all_text_contents()):
        page.set_content(
            f'<!doctype html>{link}<body style="background:#111">{examples}</body>'
        )
        page.evaluate('document.fonts.load("32px maa4zoek3")')
        assert page.locator(".maa4zoek3").evaluate(
            "e => Math.abs(e.offsetWidth - 3 * 0.744 * 32) < 1"
        )
        for style in ("wide", "board"):
            check_rack(page, page.locator(f".maa4zoek3-{style}"))


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=getenv("CHROMIUM_PATH"))
        for width in (360, 1060):
            page = browser.new_page(viewport={"width": width, "height": 900})
            check_typing(page)
            check_web_font(page)
            page.close()
        print("Live typing matches Chinese tiles at both widths.")
