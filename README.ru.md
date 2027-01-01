# AI WorkStation — Linux Edition

Локальная рабочая станция для работы с ИИ-агентами — редакция **Linux Edition** (Ver 0.1.1a).

## Поддержать проект
https://www.donationalerts.com/r/adamnoue

![DonationAlerts QR](donationalerts-qr.png)

## Что нового в 0.1.1a

- **Linux Edition:** приложение везде называется **AI WorkStation — Linux Edition** — заголовок окна, боковая панель, окно «О программе», строка старта сервера и комментарий в `run.sh`.
- **10 тем граффити:** новая кнопка **«Темы оформления»** в нижней панели (слева от «Общие настройки») открывает сетку из 10 тем и «Обычная тема»; выбор хранится в `localStorage` (`oc-chat-graffiti`).
- **Вкладка «Обучение»:** совместное обучение структуре работы и работе с памятью — два независимых переключателя и поле «Облачное хранилище» в **Настройках → Обучение**.
- **Ярлык:** `install.sh` и `ai-workstation-linux.desktop` («AI WorkStation — Linux Edition» в меню приложений, `StartupWMClass` совпадает с окном Chromium).
- **Запуск:** боковые панели по умолчанию закрыты и помечены скрытыми в HTML с самого начала — без вспышки при старте.

## Возможности
- Чат с агентом через OpenCode
- Темы общения, поиск, календарь дел
- Панель хода работы
- Дашборд: время, погода, календарь, график крипто-пары
- Настройки интерфейса и подключения
- 10 тем в стиле граффити: кнопка «Темы оформления» в нижней панели (слева от «Общие настройки»)

## Установка (терминал)

```bash
git clone https://github.com/ADaMNoue/ai-workstation.git
cd ai-workstation
sh install.sh
```

`install.sh` копирует приложение в `~/.local/share/ai-workstation-linux`, выставляет `run.sh` право на запуск и добавляет ярлык `~/.local/share/applications/ai-workstation-linux.desktop` — пункт меню **AI WorkStation — Linux Edition** с иконкой (`StartupWMClass` совпадает с окном Chromium, дубля иконки нет). Параметры: `sh install.sh --no-desktop` (только файлы), `sh install.sh --uninstall` (удалить приложение и ярлык). Запуск прямо из клона без установки: `./run.sh`.

Вручную: скопировать `ai-workstation-linux.desktop` в `~/.local/share/applications/` и заменить `@APP_DIR@` в `Exec=`, `TryExec=`, `Icon=` на абсолютный путь к папке приложения (`sed "s|@APP_DIR@|/путь/к/ai-workstation|g"`).

Нужны: `python3`, `curl`, браузер на базе Chromium, OpenCode (`opencode`) с запущенным сервисом OpenCode. Для облачной синхронизации памяти — `rclone` с remote `yandex` (см. ниже).

Приложение открывается в Chromium и использует локальный сервер `server.py` + OpenCode service. Если браузер не открылся, открой `http://127.0.0.1:8741` (порт меняется через `OPENCODE_CHAT_PORT`).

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

- `tools/enable_memory.py` добавляет пути `~/AI Memory/*.md` в массив `instructions` файла `~/.config/opencode/opencode.json` (остальные поля сохраняются): среди них `INDEX.md` (каталог малых блоков, `blocks/*.md` читаются по требованию), `WORKLOG.md` (подробный журнал работы AIW с уроками; полные записи — в `WORKLOG.jsonl`, одна строка — один JSON) и `TEAM.md` (сводка структур работы всех агентов: AIW, AIWM, AIWL). Mint учится на этом журнале;
- `tools/sync_memory.py --loop` с префиксом `MINT` забирает файлы памяти из `yandex:AI Work Station/AI Work Station Cloud/AI Memory` в `~/AI Memory`, экспортирует сессии OpenCode в `MINT-LATEST.md`/`MINT-HISTORY.md`, выгружает эти два файла обратно, пересобирает свою структуру работы `Mint_work_structure.md` и выгружает её в облачную папку `AI Team` (оттуда же забирает чужие структуры `Aiw_work_structure.md`, `Aiwm_work_structure.md` — только читает);
- при закрытии окна Chromium цикл синхронизации останавливается.

Ручной запуск одного цикла:

```bash
AIWM_MEMORY_PREFIX=MINT AIWM_MEMORY_SOURCE="на Linux Mint" python3 tools/sync_memory.py --once
```

Windows AIW импортирует `MINT-LATEST.md`/`MINT-HISTORY.md` из облака в локальную `AI Memory` и добавляет последние сообщения Mint в контекст.

## Совместное обучение структуре работы и работе с памятью

В **Настройках → Обучение** есть два независимых переключателя:

- **Режим совместного обучения структуре работы** (`teamLearning`, по умолчанию включён) — устройство кладёт свой файл `Mint_work_structure.md` в облачную папку `AI Team`, забирает оттуда структуры других устройств (например, `Aiw_work_structure.md`, `Aiwm_work_structure.md` или любой другой `<имя>_work_structure.md`) и учится по сводке `TEAM.md`;
- **Режим совместного обучения работе с памятью** (`memoryLearning`, по умолчанию включён) — тот же обмен для `Mint_memory_structure.md` и сводки `MEMORY_TEAM.md` (как каждый агент читает и пишет память, держит бюджет и не засоряет её).

Обе функции включаются и выключаются отдельно; локальные файлы при выключении остаются. Необязательное поле **Облачное хранилище** задаёт свою папку облака (rclone-путь, например `AI Work Station/AI Work Station Cloud`) — внутри неё используется папка `AI Team`. При выключенном режиме обмена нет.
