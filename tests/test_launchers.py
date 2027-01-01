"""Проверка ярлыка запуска (Desktop Entry) и установщика клиента Linux Mint (AIWL)."""

import io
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


def desktop_map(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("["):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def has_cyrillic(text):
    return bool(re.search(r"[\u0400-\u04FF]", text))


def main():
    desktop = read("ai-workstation-linux.desktop")
    install = read("install.sh")
    run = read("run.sh")
    d = desktop_map(desktop)

    # --- Desktop Entry
    check(desktop.lstrip().startswith("[Desktop Entry]"), "файл начинается с [Desktop Entry]")
    check(d.get("Version") == "1.0", "Version=1.0 — версия спецификации")
    check(d.get("Type") == "Application", "Type=Application")
    check("Linux Edition" in d.get("Name", ""), "Name содержит Linux Edition")
    check(d.get("Terminal") == "false", "Terminal=false")
    check("StartupNotify" in d, "StartupNotify задан")

    # --- пути
    check(d.get("Exec") == "@APP_DIR@/run.sh", "Exec указывает на run.sh через @APP_DIR@")
    check(d.get("TryExec") == "@APP_DIR@/run.sh", "TryExec указывает на run.sh")
    check(d.get("Icon") == "@APP_DIR@/icon.svg", "Icon указывает на icon.svg")
    check((WORK / "icon.svg").is_file(), "icon.svg существует в репозитории")
    check("/root/" not in desktop, "в .desktop нет пути /root")
    check("/home/" not in desktop, "в .desktop нет личного пути /home/...")
    check("/home/" not in install, "в install.sh нет личного пути /home/...")

    # --- StartupWMClass совпадает с --class Chromium
    wm = d.get("StartupWMClass", "")
    check(wm == "ai-workstation-linux", "StartupWMClass=ai-workstation-linux")
    check(("--class=" + wm) in run, "Chromium запускается с тем же --class")
    check("--class=eva" not in run, "старый класс окна eva убран")

    # --- язык
    check(not has_cyrillic(d.get("Comment", "")), "Comment по умолчанию без кириллицы (English)")
    check(has_cyrillic(d.get("Comment[ru]", "")), "Comment[ru] — русская локализация")
    check(not has_cyrillic(d.get("GenericName", "")), "GenericName по умолчанию без кириллицы")
    check(d.get("Categories", "").endswith(";"), "Categories завершается точкой с запятой")

    # --- install.sh
    check(install.startswith("#!/bin/sh"), "install.sh начинается с #!/bin/sh")
    check("XDG_DATA_HOME" in install, "учитывает XDG_DATA_HOME (по умолчанию ~/.local/share)")
    check('APP_ID="ai-workstation-linux"' in install, "APP_ID=ai-workstation-linux")
    check('APPS="$DATA_HOME/applications"' in install, "ставит ярлык в applications")
    check('sed "s|@APP_DIR@|$DEST|g"' in install, "подставляет реальный путь в @APP_DIR@")
    check('chmod +x "$DEST/run.sh"' in install, "выставляет +x на run.sh")
    check('chmod +x "$DESKTOP"' in install, "выставляет +x на .desktop")
    check("update-desktop-database" in install, "обновляет базу меню")
    check("--uninstall" in install, "есть удаление (--uninstall)")
    check("--no-desktop" in install, "есть установка без ярлыка (--no-desktop)")
    check("--exclude='*.bak-*'" in install, "резервные копии не копируются")
    check("--exclude='./screenshots'" in install, "скриншоты не копируются")

    # --- симуляция установки
    dest = "/home/user/.local/share/ai-workstation-linux"
    installed = desktop.replace("@APP_DIR@", dest)
    check("@APP_DIR@" not in installed, "после установки @APP_DIR@ не остаётся")
    check(("Exec=" + dest + "/run.sh") in installed, "Exec получает абсолютный путь")
    check(("Icon=" + dest + "/icon.svg") in installed, "Icon получает абсолютный путь")

    # --- run.sh
    check(run.startswith("#!/bin/sh"), "run.sh начинается с #!/bin/sh")
    check('DIR="$(cd "$(dirname "$0")" && pwd)"' in run, "run.sh сам определяет свою папку")

    # --- README
    for name in ("README.md", "README.ru.md"):
        text = read(name)
        check("install.sh" in text, name + ": описан install.sh")
        check("ai-workstation-linux.desktop" in text, name + ": упомянут файл ярлыка")

    if FAILS:
        print("\nFAILED: %d" % len(FAILS))
        return 1
    print("\nALL LAUNCHER TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
