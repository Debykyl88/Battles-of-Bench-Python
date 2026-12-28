# Contributing to Battles of Bench

First of all, thanks for being here!

Battles of Bench started in 2022 as a Batch game and eventually became a rather unnecessarily detailed terminal RPG written in Python. It's developed and maintained by Bench, but it doesn't have to be a one-person adventure forever.

Whether you're an experienced developer, a beginner learning Python, or someone who just found something hilariously broken while playing, your contributions are welcome.

## How can I contribute?

You don't need to write code to make the game better.

- **Report bugs** — Found something broken? Let us know!
- **Playtest** — Especially on Windows and Linux.
- **Fix bugs** — Small fixes are just as valuable as big ones.
- **Suggest features** — New mechanics, quality-of-life improvements and accessibility features are welcome.
- **Improve documentation** — Help make the game and its code easier to understand.
- **Improve performance** — Make things faster without sacrificing the experience.
- **Write tests** — Help catch bugs before they reach players.
- **Give feedback** — Balance, controls, visuals, sounds and the overall gameplay experience all matter.

Check the [open issues](https://github.com/chair-dev-364/Battles-of-Bench-Python/issues) to see what currently needs attention.

Never contributed to an open-source project before? That's absolutely fine. Everyone starts somewhere.

## Getting started

### Requirements

- Python 3.13 (recommended) or 3.12
- Git
- A terminal supporting ANSI escape sequences and Unicode
- A terminal size of at least 126 columns by 36 rows

Windows Terminal is recommended on Windows. The game also runs on macOS and Linux, although platform-specific issues may still exist.

### 1. Fork and clone the repository

Fork the repository using GitHub, then clone your fork:

```sh
git clone https://github.com/YOUR-USERNAME/Battles-of-Bench-Python.git
cd Battles-of-Bench-Python
```

### 2. Set up your development environment

Using a virtual environment is strongly recommended. Let's not accidentally break everything else on your computer.

**macOS and Linux**

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

**Windows**

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

If you're using Python 3.12, substitute the appropriate version in the virtual environment creation command.

The game's dependencies are listed in `requirements.txt`:

- `pygame`
- `mutagen`
- `numpy`
- `sounddevice`
- `pedalboard`

Some audio backends may require additional native libraries or a working audio output device, depending on your operating system.

On macOS, you can also launch the game using `run.command` after setting up the virtual environment.

## Finding your way around the code

The repository is organized roughly like this:

| Path | Purpose |
| --- | --- |
| `main.py` | Game entry point and initialization |
| `Scripts/functions.py` | Shared game functions and core systems |
| `Scripts/Screens/` | Terminal interface, menus, animations and rendering |
| `Scripts/Settings/` | Settings, accessibility and keybindings |
| `Scripts/Classes/` | Character classes and related combat mechanics |
| `Scripts/Caves/` | Cave exploration and mechanics |
| `Scripts/Ruins/` | Elder Ruins puzzles and mechanics |
| `Scripts/Peak/` | Mountain exploration and dragon encounters |
| `Scripts/Steppe/` | Steppe exploration and related activities |
| `Scripts/Tools/` | Development tools, previews and sound synthesis |
| `Scripts/profiles.py` | Player profile management |
| `Scripts/save_backups.py` | Save backup management |
| `Scripts/console_input.py` | Keyboard and mouse input |
| `Scripts/sound_player.py` | Audio playback |
| `Scripts/audio_renderer.py` | Dedicated audio renderer |
| `Sounds/` | Game sound assets |
| `.github/readme/` | README graphics and gameplay demonstrations |

There are also individual modules for combat, equipment, fishing, achievements and other gameplay systems directly inside `Scripts/`.

Don't feel like you need to understand the entire codebase before changing anything. Start with the area you're interested in.

## Reporting bugs

Before opening an issue, search existing open and closed issues to see whether someone has already reported the problem.

A good bug report includes:

- Your game version or commit.
- Your operating system and Python version.
- Your terminal application, if relevant.
- Steps to reproduce the bug.
- What you expected to happen.
- What actually happened.
- Relevant screenshots, error messages or logs.

If you can't reproduce something consistently, you can still report it. Just mention that.

Please remove personal information and other sensitive data from anything you upload.

## Suggesting features

Battles of Bench is open to new ideas, and the community is encouraged to help shape its future.

If you have an idea for a major feature, gameplay change or redesign, open an issue first so we can discuss it together.

This helps avoid spending hours developing something that conflicts with another planned feature or fundamentally changes an existing mechanic.

Small bug fixes, documentation improvements and straightforward quality-of-life changes can go directly into a pull request.

Good ideas can come from anyone.

## Code guidelines

Everyone codes differently, and that's perfectly fine.

You're free to use your own coding style, formatting conventions, variable names and programming approaches. You don't need to follow the conventions found elsewhere in the codebase.

What matters is that your code works and serves its intended purpose.

A few things to keep in mind:

- Keep your changes relevant to the purpose of your pull request.
- Avoid introducing unnecessary dependencies.
- Consider macOS, Windows and Linux compatibility.
- Preserve existing save compatibility whenever possible.
- Keep keyboard controls, mouse controls and accessibility settings in mind.

If your change intentionally alters gameplay balance, save formats or existing behavior, explain why in your pull request.

Your coding style is yours. Write code the way that works for you.

## Testing your changes

Please test your changes before submitting a pull request whenever possible.

At a minimum, check that the game still launches and that the functionality you've modified works as intended.

You can also check for Python syntax errors:

```sh
python -m compileall main.py Scripts
```

For audio-related changes, the repository contains an offline audio test module:

```sh
python -m Scripts.check_audio_backends
```

Run these commands from the repository root using the Python interpreter in your virtual environment.

When relevant, also test:

- Keyboard and mouse input.
- Terminal resizing and rendering.
- Different animation and accessibility settings.
- New and existing player profiles.
- Saving and loading.
- Audio playback and fallback behavior.
- Gameplay edge cases.

Use disposable test profiles or temporary save data. Don't risk your actual hero's entire career for a bug fix.

The project doesn't currently have a comprehensive automated test suite. Contributions that improve test coverage are particularly welcome.

Be honest about what you've tested. A successful syntax check is not the same thing as successful gameplay testing, and testing on one operating system doesn't prove compatibility with all three.

## Submitting a pull request

1. Fork the repository.
2. Create a new branch from the latest `main`.
3. Make and test your changes.
4. Commit your changes with a descriptive message.
5. Push your branch to your fork.
6. Open a pull request targeting `main`.

Your pull request should explain:

- What you've changed.
- Why you've changed it.
- How you've tested it.
- Any known limitations or untested scenarios.
- Whether it addresses an existing issue.
- Relevant AI usage, as described below.

If your pull request resolves an issue, you can use `Closes #123` in its description.

Screenshots or recordings are especially helpful for visual changes.

You may be asked to make adjustments during review. That's a normal part of contributing, not a rejection of your work.

## AI usage and transparency

Battles of Bench itself has been developed with significant help from AI. Pretending otherwise would be a little ridiculous.

AI tools are welcome here, whether you use them to learn, debug, review code or implement changes.

However, transparency and accountability matter.

### AI-assisted contributions

If AI has written a substantial portion of the code in your pull request, mark the description with one of these emojis:

**🏳️ or ✨**

Include a brief explanation of the AI's involvement and whether you've personally reviewed and tested the changes.

Minor AI-generated fixes, autocomplete, and ordinary AI assistance do not require an emoji.

If you submit AI-generated code yourself, make sure you understand what it does and can take responsibility for it.

### Autonomous AI contributions

Automated AI agents may open issues and pull requests, provided their involvement is clearly disclosed.

Mark these submissions with 🏳️ or ✨ and explicitly state whether a human has reviewed them.

For example:

> 🏳️ This PR was opened by Codex on an automated schedule. There’s no verification by me yet. Disregard the name attached.

Automated submissions are subject to the same quality standards as any other contribution and require human review before merging.

Please don't flood the repository with duplicate issues, speculative problems or unnecessary changes.

We welcome AI as a tool for improving the project, not as a substitute for thoughtful contributions.

### Art and audio

The game's artwork is drawn by its own code, and its sounds are synthesized using scripts in the repository. AI has assisted with writing that code.

Please respect this creative approach when contributing new artwork or sounds. Discuss significant changes to it before submitting them.

## Community

Be respectful, constructive and patient with other contributors.

Disagreements about code and gameplay are perfectly normal. Personal attacks aren't.

Battles of Bench is an independent project. Maintainer availability may vary, so please be patient when waiting for feedback or reviews.

No contribution is too small to matter.

## License

Battles of Bench is licensed under the [MIT License](LICENSE).

By submitting a contribution, you agree to make your contribution available under the same license.

Only submit code and assets that you have the right to contribute. Respect third-party licenses and include any required attribution.

---

Thanks for helping make Battles of Bench better.

See you in the village! ✨
