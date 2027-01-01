# AI WorkStation

Локальная рабочая станция для работы с ИИ-агентами (Ver 0.0.1a).

## Поддержать проект
https://www.donationalerts.com/r/adamnoue

![DonationAlerts QR](donationalerts-qr.png)

## Возможности
- Чат с агентом через OpenCode
- Темы общения, поиск, календарь дел
- Панель хода работы
- Дашборд: время, погода, календарь, график крипто-пары
- Настройки интерфейса и подключения

## Запуск
```bash
./run.sh
```

Приложение открывается в Chromium и использует локальный сервер `server.py` + OpenCode service.

## Общая память через Яндекс Диск

AIWL может читать общую память AI WorkStation с ПК и выгружать переписку Mint в ту же облачную папку. Нужны `rclone` с remote `yandex` и установленный OpenCode v2.6.7+.

Установка rclone на Linux Mint:

```bash
sudo apt update && sudo apt install -y rclone
rclone config
```

В мастере выбери `yandex`, оставь `client_id` и `client_secret` пустыми и заверши вход в браузере. Затем проверь:

```bash
rclone lsd 'yandex:AI WorkStation'
rclone ls 'yandex:AI WorkStation/AI WorkStation Cloud/AI Memory'
```

При каждом запуске `run.sh`:

- `tools/enable_memory.py` добавляет пути `~/AI Memory/*.md` в массив `instructions` файла `~/.config/opencode/opencode.json` (остальные поля сохраняются);
- `tools/sync_memory.py --loop` с префиксом `MINT` забирает файлы памяти из `yandex:AI WorkStation/AI WorkStation Cloud/AI Memory` в `~/AI Memory`, экспортирует сессии OpenCode в `MINT-LATEST.md`/`MINT-HISTORY.md` и выгружает эти два файла обратно;
- при закрытии окна Chromium цикл синхронизации останавливается.

Ручной запуск одного цикла:

```bash
AIWM_MEMORY_PREFIX=MINT AIWM_MEMORY_SOURCE="на Linux Mint" python3 tools/sync_memory.py --once
```

Windows AIW импортирует `MINT-LATEST.md`/`MINT-HISTORY.md` из облака в локальную `AI Memory` и добавляет последние сообщения Mint в контекст.
