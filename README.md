# IvyUI

<img src="assets/moon.png" width="96" height="96" alt="IvyUI crescent logo">

[Русский](#русский) · [English](#english)

## Русский

IvyUI — космический настольный интерфейс для OpenAI Codex CLI на Windows. В чате есть история, быстрые задачи, заметки, системные индикаторы и анимированный неоновый полумесяц.

- **Характер.** Цун-цун отвечает дерзко, Дэрэ-цун — мягко. Также доступен обычный режим.
- **Персонаж.** Айви машет рукой при нажатии, реагирует на диалог и показывает, когда Codex работает.
- **Подтверждения.** Карточки простым языком объясняют, какое действие хочет выполнить Codex. Подробности команды можно посмотреть перед принятием решения.
- **Язык и вложения.** Переключатель RU / EN меняет язык интерфейса. Скриншоты можно вставить через **Ctrl+V**. Файлы можно перетащить или выбрать через кнопку «Файлы».

### Запуск на Windows

1. Установите Python 3.10+ и [OpenAI Codex CLI](https://developers.openai.com/codex/cli/). Запустите Codex и войдите в аккаунт.
2. Клонируйте репозиторий или распакуйте его архив. Затем откройте PowerShell в папке с `ivy.pyw`.
3. Создайте виртуальное окружение, установите **PyQt6** и **Pillow** из `requirements.txt` и запустите приложение.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe ivy.pyw
```

Для запуска без консоли выполните `.\.venv\Scripts\pythonw.exe ivy.pyw`. IvyUI ищет Codex в каталогах из переменной PATH и в стандартном глобальном каталоге npm на Windows. По умолчанию IvyUI запрашивает подтверждения. **Авто-режим** позволяет Codex действовать без подтверждений.

История, заметки, настройки и скриншоты из буфера обмена сохраняются в `$HOME\.codex\IvyUI`. Карточки других вложений ссылаются на исходные файлы. В `config.toml.example` приведён пример настройки характера Codex.

Готовые GIF-анимации находятся в `assets/sprites/`. Для пересборки из собственных исходных MP4 положите ролики в `assets/` по шаблонам имён из `prepare_sprites.py`, дополнительно установите `opencv-python` и `numpy` и запустите `.\.venv\Scripts\python.exe prepare_sprites.py`.

## English

IvyUI is a space-themed Windows desktop interface for the OpenAI Codex CLI. The chat includes conversation history, quick tasks, notes, system indicators, and an animated neon crescent.

- **Persona.** Choose the bold Tsun-tsun style, the gentle Dere-tsun style, or the neutral mode.
- **Character.** Ivy waves when clicked, reacts to the conversation, and shows when Codex is working.
- **Approvals.** Cards explain in plain language what Codex wants to do. Review the request details before approving or declining.
- **Language and attachments.** Use the RU / EN switch to change the interface language. Paste screenshots with **Ctrl+V**. To attach files, drag them into the window or click **Files**.

### Run on Windows

1. Install Python 3.10+ and the [OpenAI Codex CLI](https://developers.openai.com/codex/cli/). Start Codex and sign in.
2. Clone the repository or extract its archive. Then open PowerShell in the directory containing `ivy.pyw`.
3. Create a virtual environment, install **PyQt6** and **Pillow** from `requirements.txt`, and start the app.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe ivy.pyw
```

Run `.\.venv\Scripts\pythonw.exe ivy.pyw` to launch without a console. IvyUI looks for Codex on PATH and in the default global npm directory on Windows. IvyUI asks for approval by default. **Auto mode** lets Codex act without prompting.

Chat history, notes, preferences, and screenshots pasted from the clipboard are stored in `$HOME\.codex\IvyUI`. Other attachment cards link to the original files. See `config.toml.example` for an example of how to configure the Codex persona.

Ready-to-use GIFs are in `assets/sprites/`. To rebuild the GIFs from your own MP4 clips, place the clips in `assets/` and follow the filename patterns in `prepare_sprites.py`. Install `opencv-python` and `numpy`, then run `.\.venv\Scripts\python.exe prepare_sprites.py`.
