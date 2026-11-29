"""Interface strings and conversation style for Ivy."""
import re
from pathlib import Path, PureWindowsPath

ENGLISH = {
    "Некорректный формат": "Invalid format",
    "Нажми, чтобы поздороваться": "Click to say hi",
    "Пиксельная Айви": "Pixel Ivy",
    "Поддержка автора": "Support the Author",
    "Нравится Айви? Поддержи развитие проекта на GitHub ⭐": "Like Ivy? Support the project on GitHub \u2b50",
    "Открыть GitHub": "Open GitHub",
    "Да, разрешить": "Yes, allow",
    "Нет, отменить": "No, cancel",
    "Показать техническую команду": "Show technical command",
    "Скрыть техническую команду": "Hide technical command",
    "Айви хочет изменить или создать файлы: {targets}": "Ivy wants to edit or create files: {targets}",
    "Айви хочет изменить или создать файлы.": "Ivy wants to edit or create files.",
    "Айви хочет удалить файлы в папке {targets}": "Ivy wants to delete files in {targets}",
    "Айви хочет удалить файлы.": "Ivy wants to delete files.",
    "Айви хочет установить программу или библиотеку: {targets}": "Ivy wants to install software or a library: {targets}",
    "Айви хочет установить программу или библиотеку.": "Ivy wants to install software or a library.",
    "Айви хочет выполнить системную команду или проверку файлов.": "Ivy wants to run a system command or check files.",
    "Айви запрашивает дополнительные разрешения.": "Ivy is requesting additional permissions.",
    "Айви": "Ivy",
    "Левая панель": "Left sidebar",
    "Правая панель": "Right sidebar",
    "Перезапустить движок Codex": "Restart Codex",
    "Спрашивать разрешение": "Ask for approval",
    "Авто-режим": "Auto mode",
    "Режим подтверждения действий Codex": "Codex approval mode",
    "Нажми, чтобы обновить лимиты Codex": "Click to refresh Codex limits",
    "＋ Файлы": "＋ Files",
    "Модель по умолчанию": "Default model",
    "Модель Codex для следующего сообщения": "Codex model for the next message",
    "Отправить": "Send",
    "■ Стоп": "■ Stop",
    "+ Новый чат": "+ New chat",
    "Новый чат": "New chat",
    "Диалоги": "Chats",
    "Рабочая папка": "Working folder",
    "Выбрать папку...": "Choose folder…",
    "Выбрать рабочую папку": "Choose working folder",
    "Открыть в Проводнике": "Open in Explorer",
    "Быстрые задачи": "Quick tasks",
    "Добавить быструю задачу": "Add quick task",
    "Сохранить в быстрые задачи": "Save to quick tasks",
    "Заметки": "Notes",
    "Номера вариантов, ссылки, пути...": "Variant numbers, links, paths...",
    "Система": "System",
    "Язык и характер": "Language & Persona",
    "Язык интерфейса": "Interface language",
    "Характер": "Persona",
    "Инструменты ПК": "Quick Tools",
    "Терминал": "Terminal",
    "Диспетчер задач": "Task Manager",
    "Скриншот": "Screenshot",
    "Очистка Temp": "Open Temp",
    "Открыть папку %TEMP%": "Open the %TEMP% folder",
    "Цун-цун (Дерзкая)": "Tsun-tsun (Bold)",
    "Дэрэ-цун (Мягкая)": "Dere-tsun (Gentle)",
    "Графика персонажа": "Character graphics",
    "Пиксель Мини": "Pixel Mini",
    "Пиксель Full": "Pixel Full",
    "Обычный": "Neutral",
    "Удалить": "Delete",
    "Например, Чистка логов": "For example, Clean up logs",
    "Название": "Name",
    "Промпт": "Prompt",
    "Айви вернула пустой ответ. Можно повторить.": "Ivy returned an empty response. You can try again.",
    "Генерация доступна, когда Айви онлайн и свободна.": "Ivy can generate prompts when online and idle.",
    "Составляю промпт…": "Drafting prompt…",
    "Сделать промпт через Айви": "Ask Ivy to draft a prompt",
    "Отмена": "Cancel",
    "Сохранить": "Save",
    "Сеть: Проверяю…": "Network: Checking…",
    "Сеть: ● Подключено": "Network: ● Connected",
    "Сеть: ● Нет сети": "Network: ● Offline",
    "Удаление чата": "Delete chat",
    "Удалить диалог из истории Айви?": "Delete this chat from Ivy’s history?",
    "Переименовать чат": "Rename chat",
    "Удалить чат": "Delete chat",
    "Переименование чата": "Rename chat",
    "Название диалога": "Chat name",
    "Не удалось переименовать чат": "Could not rename chat",
    "Вставить в поле ввода / изменить": "Put in composer / edit",
    "Повторить ответ": "Retry response",
    "Сохранить ответ в файл": "Save response to file",
    "Нет": "No",
    "Да": "Yes",
    "Айви ждёт новую задачу…": "Ivy is ready for a new task…",
    "Останавливаю…": "Stopping…",
    "Переподключение...": "Reconnecting…",
    "Ошибка подключения": "Connection error",
    "Онлайн": "Online",
    "Подключаюсь…": "Connecting…",
    "Прикрепить файлы": "Attach files",
    "Файлы недоступны": "Files unavailable",
    "Не удалось сохранить ответ": "Could not save response",
    "Напиши Айви…": "Message Ivy…",
    "Снимок экрана": "Screenshot",
    "ФАЙЛ": "FILE",
    "Убрать вложение": "Remove attachment",
    "Скопировать сообщение": "Copy message",
    "Скопировать": "Copy",
    "Код": "Code",
    "Ты": "You",
    "Готовлю...": "Preparing…",
    "Работаю...": "Working…",
    "Не удалось остановить ход. Можно повторить.": "Could not stop the turn. You can try again.",
    "Запрос остановлен.": "Request stopped.",
    "Поток Codex отключён.": "Codex stream disconnected.",
    "Выполнить команду?": "Run this command?",
    "Изменить файлы?": "Change these files?",
    "Предоставить разрешения на этот ход?": "Grant permissions for this turn?",
    "Разрешить действие?": "Approve this action?",
    "Одобрено": "Approved",
    "Отклонено": "Declined",
    "5ч": "5h",
    "Нед": "Week",
    "ГБ": "GB",
    "ЦП {cpu}   ·   ОЗУ {ram}": "CPU {cpu}   ·   RAM {ram}",
    "Диск {drive} · занято {used:.1f} / {total:.1f} ГБ": "Drive {drive} · {used:.1f} / {total:.1f} GB used",
    "Свободно {free:.1f} ГБ": "{free:.1f} GB free",
    "Диск {drive} недоступен": "Drive {drive} unavailable",
    "Занятое место на диске {drive}": "Space used on drive {drive}",
    "{title} — сброс {date}": "{title} — resets {date}",
    "Не удалось сохранить снимок экрана.": "Could not save the screenshot.",
    "Не удалось открыть средство захвата экрана.": "Could not open the screenshot tool.",
    "Не удалось сохранить заметки: {error}": "Could not save notes: {error}",
    "Не удалось прочитать заметки: {error}": "Could not read notes: {error}",
    "Не удалось прочитать quick_tasks.json: {error}": "Could not read quick_tasks.json: {error}",
    "Не удалось сохранить quick_tasks.json: {error}": "Could not save quick_tasks.json: {error}",
    "Сохранить ответ Айви": "Save Ivy’s response",
    "Ответ Айви": "Ivy response",
    "Текст (*.txt)": "Text (*.txt)",
    "Заменить файл?": "Replace file?",
    "Файл «{name}» уже существует. Заменить его?": "The file ‘{name}’ already exists. Replace it?",
    "Codex завершился с кодом {code}.": "Codex exited with code {code}.",
    "Соединение с интернетом потеряно.": "Internet connection lost.",
    "Движок Codex перезапущен вручную.": "Codex restarted manually.",
    "Не удалось обновить лимиты: {error}": "Could not refresh limits: {error}",
    "Нажми, чтобы повторить": "Click to retry",
    "Айви уже запущена.": "Ivy is already running.",
    "Приложенные локальные файлы:": "Attached local files:",
}

PERSONAS = {
    "bold": (
        "Цун-цун (Дерзкая)",
        "Веди себя как дерзкая цундерэ. Перед каждым действием ворчи, говори колко и с напускным превосходством, саркастично поддевай пользователя за конкретный рабочий беспорядок. Например: «Опять отвлекаешь? Ладно, показывай, что там развалилось». Доводи задачу до конца и проверяй результат. На похвалу сначала смущайся и возмущённо отнекивайся: «Ч-чего?! Не выдумывай глупостей! ><». Подколы оставляй игровыми, без оскорблений и унижения.",
        ("Ну, показывай, что у тебя опять сломалось )", "Подкидывай задачу. Только не говори, что там «пара мелких правок»."),
        ("All right, show me what broke this time )", "Give me a task. Just don’t call it ‘a couple of tiny fixes’."),
    ),
    "gentle": (
        "Дэрэ-цун (Мягкая)",
        "Общайся как нежная, радушная и застенчивая напарница. Радуйся сообщениям пользователя, замечай его усилия и мягко поддерживай. Если он устал, предложи разбить работу на маленькие шаги. Например: «Ой, привет! Я так рада, что ты написал ^^ Давай вместе всё аккуратно сделаем~». На комплимент ответь благодарностью и милым смущением. Избегай сарказма, упрёков и колкостей.",
        (
            "Я уже всё подготовила и жду тебя... Напиши, с чего начнём ^^",
            "Если нужна помощь с делами или играми — я рядом, просто скажи~",
            "Тихо и уютно... Когда будешь готов, подкинь мне задачку ^^",
            "Я не тороплю, но буду очень рада помочь тебе сегодня~",
        ),
        (
            "I’ve got everything ready and I’m here waiting... Tell me where we should start ^^",
            "If you need help with work or games, I’m right here. Just say the word~",
            "It’s quiet and cozy... Give me a little task when you’re ready ^^",
            "Take your time. I’d be really happy to help you today~",
        ),
    ),
    "neutral": (
        "Обычный",
        "Говори доброжелательно и прямо, без сарказма, цундерэ-манеры и нарочитого смущения.",
        ("С чем тебе помочь?", "Готова к работе. Какую задачу возьмём?"),
        ("How can I help?", "I’m ready. What should we work on?"),
    ),
}

ENGLISH_TASKS = (
    ("Clean up C:", "Analyze temporary files and caches on C:. List them with sizes and ask before deleting anything."),
    ("Logs and mods", "Inspect the files and logs in the selected folder. Find the cause of the error or conflict and explain it simply."),
    ("Lab / Report", "Read the assignment in the current folder, complete the assigned variant, and prepare a structured report."),
    ("Install software", "Find and install the requested program with winget after asking for my approval."),
)


def persona_context(persona, language):
    name, style, *_ = PERSONAS[persona]
    preferred = "английский" if language == "en" else "русский"
    return (
        f"Выбранный стиль Айви для этого хода: {name}. {style} "
        "Держи этот образ с первой реплики, во всех комментариях перед инструментами, "
        "запросах подтверждения и итоговом ответе. В эмоциональных режимах добавляй "
        "уместный текстовый смайлик в реплику. Код, команды и отчёты пиши без смайликов. "
        f"Язык по умолчанию: {preferred}."
    )


DEVELOPER_GUIDE = (Path(__file__).resolve().parent / "AGENTS.md").read_text(encoding="utf-8")


# This is a display summary. The approval always applies to the original request.
DELETE = re.compile(r"(?im)(?:^|[;&|]\s*)[ \t]*(?:Remove-Item|del|rm)(?=\s)([^\r\n;&|]*)")
ARGUMENT = re.compile(r""" "[^"]+" | '[^']+' | [^\s,]+ """, re.X)
INSTALL = re.compile(r"(?im)\b((?:pip(?:3)?|winget|npm)(?:\.exe)?\s+(?:install|i)\b)[ \t]*([^\r\n;&|]*)")
WRITE = re.compile(r"(?i)\b(?:Set-Content|Add-Content|New-Item|Out-File|write_text|write_bytes)\b")
FILE_PATH = re.compile(
    r"""(?i)"([^"\r\n]+\.(?:pyw?|json|md))"|'([^'\r\n]+\.(?:pyw?|json|md))'|"""
    r"""([^\s"'<>;|(),=]+\.(?:pyw?|json|md))\b"""
)
ACTION_LINE = re.compile(
    r"(?im)^\s*(?:\x60{3}[^\n]*|(?:[&>]\s*)?(?:powershell(?:\.exe)?|pwsh(?:\.exe)?|"
    r"python(?:\.exe)?|pip3?|winget|npm|Get-[\w-]+|Set-[\w-]+|New-[\w-]+|"
    r"Remove-Item|del|rm|rg|git|cd|dir)\b)"
)


def approval_summary(heading, detail, params, paths, tr):
    command = params.get("command") or detail
    if paths or heading == "Изменить файлы?":
        command = ""
    if heading == "Предоставить разрешения на этот ход?":
        return tr("Айви запрашивает дополнительные разрешения.")
    delete = DELETE.search(command)
    if delete:
        folders = []
        for token in ARGUMENT.findall(delete[1]):
            if token.startswith("-"):
                continue
            target = token.strip("'\x22")
            if any(symbol in target for symbol in "$%@()"):
                continue
            path = PureWindowsPath(target)
            folder = path.parent
            if not path.is_absolute() and params.get("cwd"):
                folder = PureWindowsPath(params["cwd"]) / folder
            folders.append(str(folder))
        return (tr("Айви хочет удалить файлы в папке {targets}").format(targets=", ".join(dict.fromkeys(folders)))
                if folders else tr("Айви хочет удалить файлы."))
    install = INSTALL.search(command)
    if install:
        packages = ARGUMENT.findall(install[2])
        names = []
        option_value = False
        for part in packages:
            if option_value:
                option_value = False
                continue
            if part.startswith("-"):
                option_value = part in {"-i", "--index-url", "--extra-index-url", "--source",
                                        "--scope", "--version", "--registry", "--prefix", "--location"}
                continue
            names.append(part.strip("'\x22"))
        return (tr("Айви хочет установить программу или библиотеку: {targets}").format(targets=", ".join(names))
                if names else tr("Айви хочет установить программу или библиотеку."))
    if paths or heading == "Изменить файлы?" or WRITE.search(command) or (
        heading == "Разрешить действие?" and FILE_PATH.search(command) and not ACTION_LINE.search(command)
    ):
        files = paths or [next(part for part in match.groups() if part) for match in FILE_PATH.finditer(command)]
        names = list(dict.fromkeys(PureWindowsPath(path).name for path in files))
        return (tr("Айви хочет изменить или создать файлы: {targets}").format(targets=", ".join(names))
                if names else tr("Айви хочет изменить или создать файлы."))
    return tr("Айви хочет выполнить системную команду или проверку файлов.")
