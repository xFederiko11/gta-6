"""Common user-facing interactions for the production browser checks."""


def select_reader_theme(page, theme):
    choice = page.locator(f'[data-theme-choice="{theme}"]')
    if choice.is_visible():
        choice.click()
        return

    # On the new header the choices are inside a native, collapsed menu.
    # Open it with the same control a reader uses, then close it so the
    # subsequent layout and screenshot checks measure the article itself.
    menu = page.locator('header.ed-nav-v3 details.v-menu')
    summary = menu.locator('summary')
    assert menu.count() == 1 and menu.get_attribute('open') is None, (page.url, theme)
    scroll = page.evaluate('window.scrollY')
    summary.click()
    choice.click()
    summary.click()
    assert menu.get_attribute('open') is None
    page.evaluate('y => window.scrollTo({top:y, behavior:"instant"})', scroll)
