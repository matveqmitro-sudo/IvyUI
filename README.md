# IvyUI

- [Русский](#русский) · [Запуск](#запуск-на-windows) · [Спрайты](#спрайты) · [Частые вопросы](#частые-вопросы) · [Поддержка автора](#поддержка-автора--support-the-author)
- [English](#english) · [Run on Windows](#run-on-windows) · [Sprites](#sprites) · [FAQ](#faq) · [Support the Author](#поддержка-автора--support-the-author)

<img src="assets/logo_animated.gif" width="96" height="96" alt="IvyUI crescent logo">

<p>
  <img src="assets/screenshots/demo_preview.gif" width="70%" alt="IvyUI demo showing the animated starfield, crescent and character, the RU/EN and persona switches, and a command approval card">
  <img src="assets/screenshots/demo_full_character.gif" width="26%" alt="Full-size Ivy cycling through idle, wave, blush, pout, and work">
</p>

## Русский

IvyUI — космический настольный интерфейс для OpenAI Codex CLI на Windows. В чате есть история, быстрые задачи, заметки, системные индикаторы и анимированный неоновый полумесяц.

- **Характер.** Цун-цун отвечает дерзко, Дэрэ-цун — мягко. Также доступен обычный режим.
- **Персонаж.** Айви машет рукой при нажатии, реагирует на диалог и показывает, когда Codex работает.
- **Подтверждения.** Карточки простым языком объясняют, какое действие хочет выполнить Codex. Подробности команды можно посмотреть перед принятием решения.
- **Язык и вложения.** Переключатель RU / EN меняет язык интерфейса. Скриншоты можно вставить через **Ctrl+V**. Файлы можно перетащить или выбрать через кнопку «Файлы».

### Запуск на Windows

#### Способ 1: Автоматическая установка через Codex CLI (рекомендуется)

Откройте Codex CLI командой `codex` в PowerShell на Windows и вставьте запрос ниже целиком. Для установки нужны Git и Python 3.10+.

```text
Установи IvyUI на Windows. Выполни установку сам и сообщи результат.
1. В каталоге ~/.codex выполни:
   git clone https://github.com/matveqmitro-sudo/IvyUI.git
   Если там уже есть клон этого репозитория, используй его. Если
   папка занята другими файлами, сообщи об этом и сохрани их.
2. Создай .venv через py -3 -m venv .venv, если окружения ещё нет.
   Установи requirements.txt через .\.venv\Scripts\python.exe -m pip
   install -r requirements.txt.
3. Скопируй config.toml.example в ~/.codex/config.toml, если этого
   файла ещё нет. Сохрани существующий конфиг Codex, если он есть.
4. Найди фактическую папку рабочего стола через
   [Environment]::GetFolderPath('DesktopDirectory'). Создай ярлык
   «Айви.lnk» с помощью WScript.Shell. Укажи абсолютный путь к
   .venv\Scripts\pythonw.exe как цель, абсолютный путь к ivy.pyw в
   кавычках как аргумент, папку IvyUI как рабочую папку и
   assets\ivy.ico как значок. Если одноимённый ярлык уже существует
   и указывает на другое приложение, сохрани его и сообщи о
   конфликте.
5. Проверь, что зависимости установились, а цель и аргумент ярлыка
   существуют. Сообщи путь к ярлыку и результат проверки.
```

#### Способ 2: Ручная установка

1. **Скачайте репозиторий.** В PowerShell с установленным Git выполните:

   ```powershell
   git clone https://github.com/matveqmitro-sudo/IvyUI.git
   cd IvyUI
   ```

   Используйте код с осторожностью. Для скачивания без Git нажмите зелёную кнопку **Code → Download ZIP** вверху страницы, распакуйте архив и откройте PowerShell в папке с `ivy.pyw`.

2. Установите Python 3.10+ и [OpenAI Codex CLI](https://learn.chatgpt.com/docs/codex/cli). Запустите Codex и войдите в аккаунт.
3. Создайте виртуальное окружение, установите **PyQt6** и **Pillow** из `requirements.txt` и запустите приложение с консолью.

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe ivy.pyw
   ```

Для запуска без консоли, как через ярлык автоматической установки, выполните `.\.venv\Scripts\pythonw.exe ivy.pyw`. IvyUI ищет Codex в каталогах из переменной PATH и в стандартном глобальном каталоге npm на Windows. По умолчанию IvyUI запрашивает подтверждения. **Авто-режим** позволяет Codex действовать без подтверждений.

В `config.toml.example` приведён пример настройки характера Codex.

### Спрайты

Готовые GIF-анимации находятся в `assets/sprites/`. Для пересборки положите свои MP4 в `assets/` по шаблонам имён из `prepare_sprites.py`. Из папки IvyUI установите дополнительные зависимости и запустите скрипт.

```powershell
.\.venv\Scripts\python.exe -m pip install opencv-python numpy
.\.venv\Scripts\python.exe prepare_sprites.py
```

### Частые вопросы

- **Что делать, если `py -3` не найден?** Выполните `python --version`. Если команда показывает Python 3.10 или новее, создайте окружение командой `python -m venv .venv`. Если `python` тоже недоступен, установите Python 3.10+ с добавлением в PATH и откройте новое окно PowerShell.
- **Что делать, если папка установки или ярлык уже заняты?** Используйте существующий клон IvyUI, если он есть. Если `~/.codex/IvyUI` занята другими файлами, выберите свободную папку для клона и сохраните существующий `~/.codex/config.toml`. Если `Айви.lnk` указывает на другое приложение, задайте новому ярлыку другое имя.
- **Где хранятся данные и спрайты?** История, заметки, настройки и скриншоты из буфера обмена сохраняются в `$HOME\.codex\IvyUI`. Карточки других вложений ссылаются на исходные файлы. Готовые спрайты лежат в `assets/sprites/` внутри клона.

## English

IvyUI is a space-themed Windows desktop interface for the OpenAI Codex CLI. The chat includes conversation history, quick tasks, notes, system indicators, and an animated neon crescent.

- **Persona.** Choose the bold Tsun-tsun style, the gentle Dere-tsun style, or the neutral mode.
- **Character.** Ivy waves when clicked, reacts to the conversation, and shows when Codex is working.
- **Approvals.** Cards explain in plain language what Codex wants to do. Review the request details before approving or declining.
- **Language and attachments.** Use the RU / EN switch to change the interface language. Paste screenshots with **Ctrl+V**. To attach files, drag them into the window or click **Files**.

### Run on Windows

#### Method 1: Automatic installation with Codex CLI (recommended)

Start Codex CLI by running `codex` in PowerShell on Windows and paste the entire prompt below. Git and Python 3.10+ are required.

```text
Install IvyUI on Windows. Perform the installation and report the result.
1. From the ~/.codex directory, run:
   git clone https://github.com/matveqmitro-sudo/IvyUI.git
   Reuse an existing checkout of this repository. If the directory
   contains unrelated files, preserve them and report the conflict.
2. If .venv is missing, create it with py -3 -m venv .venv. Install
   requirements.txt with .\.venv\Scripts\python.exe -m pip install
   -r requirements.txt.
3. Copy config.toml.example to ~/.codex/config.toml if that file is
   missing. Preserve any existing Codex configuration.
4. Find the actual desktop folder with
   [Environment]::GetFolderPath('DesktopDirectory'). Create a
   shortcut named Айви.lnk using WScript.Shell. Use the absolute
   path to .venv\Scripts\pythonw.exe as the target, the quoted
   absolute path to ivy.pyw as the argument, the IvyUI directory as
   the working directory, and assets\ivy.ico as the icon. If a
   shortcut with that name points to another app, preserve it and
   report the conflict.
5. Verify that the dependencies installed and that the shortcut
   target and script exist. Report the shortcut path and
   verification result.
```

#### Method 2: Manual installation

1. **Download the repository.** With Git installed, run these commands in PowerShell:

   ```powershell
   git clone https://github.com/matveqmitro-sudo/IvyUI.git
   cd IvyUI
   ```

   Use the commands with caution. To download without Git, choose the green **Code → Download ZIP** button at the top of the page, extract the archive, and open PowerShell in the folder containing `ivy.pyw`.

2. Install Python 3.10+ and the [OpenAI Codex CLI](https://learn.chatgpt.com/docs/codex/cli). Start Codex and sign in.
3. Create a virtual environment, install **PyQt6** and **Pillow** from `requirements.txt`, and start the app with a console.

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe ivy.pyw
   ```

To launch without a console, as the automatic setup shortcut does, run `.\.venv\Scripts\pythonw.exe ivy.pyw`. IvyUI looks for Codex on PATH and in the default global npm directory on Windows. IvyUI asks for approval by default. **Auto mode** lets Codex act without prompting.

See `config.toml.example` for an example of how to configure the Codex persona.

### Sprites

Ready-to-use GIFs are in `assets/sprites/`. To rebuild them, put your MP4 clips in `assets/` using the filename patterns in `prepare_sprites.py`. From the IvyUI directory, install the extra dependencies and run the script.

```powershell
.\.venv\Scripts\python.exe -m pip install opencv-python numpy
.\.venv\Scripts\python.exe prepare_sprites.py
```

### FAQ

- **What if `py -3` is missing?** Run `python --version`. If it reports Python 3.10 or later, create the environment with `python -m venv .venv`. If `python` is also unavailable, install Python 3.10 or later, add it to PATH, and open a new PowerShell window.
- **What if the installation folder or shortcut is already in use?** Reuse an existing IvyUI checkout. If `~/.codex/IvyUI` contains unrelated files, choose an unused folder for the clone and keep your existing `~/.codex/config.toml`. If `Айви.lnk` points to another app, give the new shortcut a different name.
- **Where are data and sprites stored?** Chat history, notes, preferences, and screenshots pasted from the clipboard are stored in `$HOME\.codex\IvyUI`. Other attachment cards link to the original files. Ready-to-use sprites are in `assets/sprites/` inside the checkout.

## Поддержка автора / Support the Author

[![Boosty](https://img.shields.io/badge/Boosty-F15F2C?style=flat-square&logo=boosty&logoColor=white)][boosty]
[![Dalink](https://img.shields.io/badge/Dalink-7C3AED?style=flat-square)][dalink]
[![Telegram](https://img.shields.io/badge/Telegram-26A5E4?style=flat-square&logo=telegram&logoColor=white)][telegram]
[![Star on GitHub](https://img.shields.io/badge/GitHub-Star-E6A700?style=flat-square&logo=github)](https://github.com/matveqmitro-sudo/IvyUI)

**Русский.** Поддержать разработку и новые анимации можно на [Boosty][boosty], отправить быстрый донат через [Dalink][dalink], а поделиться идеями в [Telegram][telegram]. Если проект оказался полезным, поставьте ⭐ репозиторию на GitHub.

**English.** Support development and new animation packs on [Boosty][boosty], make a quick donation through [Dalink][dalink], or share feedback and ideas on [Telegram][telegram]. If IvyUI helped you, give the repository a ⭐ on GitHub.

[boosty]: https://boosty.to/skameycka
[dalink]: https://dalink.to/skameycka
[telegram]: https://t.me/Skameyckka
