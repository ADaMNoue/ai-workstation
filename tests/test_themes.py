"""Проверка тем оформления граффити (10 тем) в клиенте Linux Mint (AIWL)."""

import io
import json
import pathlib
import re
import sys

WORK = pathlib.Path(__file__).resolve().parent.parent
FAILS = []


def check(condition, message):
    if condition:
        print("  OK  " + message)
    else:
        FAILS.append(message)
        print("  FAIL " + message)


def read(name):
    return io.open(WORK / name, encoding="utf-8").read()


def main():
    html = read("index.html")
    js = read("app.js")
    css = read("style.css")
    i18n = read("i18n.js")

    # --- кнопка в нижней панели слева от «Общие настройки»
    btn = html.find('id="bottomThemes"')
    settings = html.find('id="sideSettingsBtn"')
    check(btn > 0, "кнопка «Темы оформления» добавлена")
    check(settings > 0 and btn < settings, "кнопка стоит слева от «Общие настройки»")
    check('class="bottom-btn"' in html[btn - 120:btn + 60], "кнопка в стиле кнопки «Темы» (bottom-btn)")
    check("\u0422\u0435\u043c\u044b \u043e\u0444\u043e\u0440\u043c\u043b\u0435\u043d\u0438\u044f" in html, "надпись «Темы оформления» в разметке")

    # --- 10 тем
    m = re.search(r'const GRAFFITI_THEMES = \[(.*?)\n  \];', js, re.S)
    check(bool(m), "таблица GRAFFITI_THEMES найдена")
    body = m.group(1) if m else ""
    ids = re.findall(r"id: '(g\d+)'", body)
    check(len(ids) == 10, "в таблице ровно 10 тем (получено %d)" % len(ids))
    check(ids == ["g%d" % i for i in range(1, 11)], "идентификаторы g1..g10 по порядку")
    for name in ["\u0421\u0442\u0440\u0438\u0442-\u043a\u043b\u0430\u0441\u0441\u0438\u043a\u0430", "\u041a\u0438\u0440\u043f\u0438\u0447", "\u0425\u0430\u0440\u0434\u043a\u043e\u0440", "\u0421\u043f\u0440\u0435\u0439-\u0437\u0430\u043a\u0430\u0442"]:
        check(name in body, "тема «%s» в списке" % name)

    # --- механика
    check("function applyGraffitiTheme(" in js, "applyGraffitiTheme определена")
    check("function openThemes(" in js, "openThemes определена")
    check("oc-chat-graffiti" in js, "выбор хранится в localStorage (oc-chat-graffiti)")
    check("root.dataset.graffiti = theme.id" in js, "тема ставит data-graffiti на html")
    check("applyGraffitiTheme(savedGraffitiId())" in js, "тема применяется при запуске")
    check("$('bottomThemes')?.addEventListener('click', openThemes)" in js, "кнопка открывает окно тем")

    # --- стили
    check(".theme-option" in css and ".theme-swatch" in css and ".theme-grid" in css, "стили окна тем есть")
    check("html[data-graffiti]" in css, "стили темы граффити есть (html[data-graffiti])")

    # --- i18n
    mp = re.search(r'const PAIRS = (\[.*?\]);\n', i18n, re.S)
    pairs = json.loads(mp.group(1))
    mx = re.search(r'const X = (\{.*?\});\n', i18n, re.S)
    langs = json.loads(mx.group(1))
    check(all(len(v) == len(pairs) for v in langs.values()), "переводы выровнены по длине (%d)" % len(pairs))
    ru_keys = [p[0] for p in pairs]
    check("\u0422\u0435\u043c\u044b \u043e\u0444\u043e\u0440\u043c\u043b\u0435\u043d\u0438\u044f" in ru_keys, "в словаре есть «Темы оформления»")
    check("\u041e\u0431\u044b\u0447\u043d\u0430\u044f \u0442\u0435\u043c\u0430" in ru_keys, "в словаре есть «Обычная тема»")
    for name in ["\u0421\u0442\u0440\u0438\u0442-\u043a\u043b\u0430\u0441\u0441\u0438\u043a\u0430", "\u0425\u0440\u043e\u043c", "\u0421\u043f\u0440\u0435\u0439-\u0437\u0430\u043a\u0430\u0442"]:
        check(name in ru_keys, "в словаре есть тема «%s»" % name)

    # --- Linux Edition
    check("Linux Edition" in html, "Linux Edition в разметке")
    check(html.count("Linux Edition") >= 3, "Linux Edition в title, шапке и блоке «об авторе» (%d)" % html.count("Linux Edition"))
    check("Linux Edition" in js, "Linux Edition в окне «О программе»")
    check(".side-edition" in css and ".side-about-edition" in css and ".about-edition" in css, "стили Linux Edition есть")
    check("AI WorkStation \u2014 Linux Edition" in html, "заголовок страницы: AI WorkStation — Linux Edition")

    # --- версия
    check("Ver 0.1.1a" in html, "версия 0.1.1a в разметке")
    check("Ver 0.1.1a</div>" in js, "версия 0.1.1a в «О программе»")
    check("Ver 0.0.1a" not in html, "старая версия 0.0.1a убрана из разметки")

    if FAILS:
        print("\nFAILED: %d" % len(FAILS))
        return 1
    print("\nALL THEME TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
