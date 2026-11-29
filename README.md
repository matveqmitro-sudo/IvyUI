# IvyUI

<img src="assets/moon.png" width="96" height="96" alt="IvyUI crescent logo">

[Русский](#русский) · [English](#english)

## Русский

IvyUI — космический настольный интерфейс для OpenAI Codex CLI на Windows. В чате есть история, быстрые задачи, заметки, системные индикаторы и анимированный неоновый полумесяц.

- **Характер.** Цун-цун отвечает дерзко, Дэрэ-цун — мягко. Также доступен обычный режим.
- **Персонаж.** Айви машет при нажатии, реагирует на диалог и показывает, когда Codex работает.
- **Подтверждения.** Карточки объясняют человеческим языком, какое действие просит разрешить Codex. Подробности запроса можно посмотреть перед решением.
- **Язык и вложения.** Переключатель RU / EN меняет язык интерфейса. Скриншоты можно вставить через **Ctrl+V**. Файлы можно перетащить или выбрать кнопкой **Файлы**.

### Запуск на Windows

1. Установи Python 3.10+ и [OpenAI Codex CLI](https://developers.openai.com/codex/cli/). Запусти Codex и войди в аккаунт.
2. Склонируй репозиторий или распакуй его архив и открой PowerShell в папке с `ivy.pyw`.
3. Создай виртуальное окружение, установи **PyQt6** и **Pillow** из `requirements.txt` и запусти приложение.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe ivy.pyw
```

Для запуска без консоли выполни `.\.venv\Scripts\pythonw.exe ivy.pyw`. IvyUI ищет Codex в PATH и стандартной папке глобального npm на Windows. По умолчанию IvyUI запрашивает подтверждения. **Авто-режим** позволяет Codex действовать без подтверждений.

История, заметки, настройки и снимки из буфера сохраняются в `$HOME\.codex\IvyUI`. Карточки других вложений ссылаются на исходные файлы. В `config.toml.example` есть пример глобальных настроек характера Codex.

Готовые GIF лежат в `assets/sprites/`. Для пересборки из собственных исходных MP4 положи ролики в `assets/` по шаблонам имён из `prepare_sprites.py`, установи дополнительно `opencv-python` и `numpy` и запусти `.\.venv\Scripts\python.exe prepare_sprites.py`.

## English

IvyUI is a space-themed Windows desktop interface for the OpenAI Codex CLI. The chat includes history, quick tasks, notes, system indicators, and an animated neon crescent.

- **Persona.** Tsun-tsun is bold, Dere-tsun is gentle, and a neutral mode is available.
- **Character.** Ivy waves when clicked, reacts to the conversation, and shows when Codex is working.
- **Approvals.** Cards explain in plain language what Codex wants to do. You can review the request details before deciding.
- **Language and attachments.** Switch the interface between Russian and English with RU / EN. Paste screenshots with **Ctrl+V**, drag in files, or use **Files**.

### Run on Windows

1. Install Python 3.10+ and the [OpenAI Codex CLI](https://developers.openai.com/codex/cli/). Start Codex and sign in.
2. Clone the repository or extract its archive and open PowerShell in the directory containing `ivy.pyw`.
3. Create a virtual environment, install **PyQt6** and **Pillow** from `requirements.txt`, and start the app.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe ivy.pyw
```

Run `.\.venv\Scripts\pythonw.exe ivy.pyw` to launch without a console. IvyUI looks for Codex on PATH and in the default Windows global npm directory. IvyUI asks for approval by default. **Auto mode** lets Codex act without prompting.

Chat history, notes, preferences, and clipboard screenshots are stored in `$HOME\.codex\IvyUI`. Other attachment cards point to their original files. See `config.toml.example` for example global Codex persona settings.

Ready-to-use GIFs are in `assets/sprites/`. To rebuild them from your own MP4 source clips, place the clips in `assets/` using the filename patterns in `prepare_sprites.py`, install `opencv-python` and `numpy`, then run `.\.venv\Scripts\python.exe prepare_sprites.py`.
