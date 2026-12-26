# ps5-payload-catalog

A custom source for [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager), generated from the GitHub releases of the payloads listed in [`sources.json`](sources.json). A GitHub Action rebuilds it every 3 hours, so new releases show up without anyone publishing a catalog by hand.

## Add the source

In Payload Manager: **Settings → Manage Sources → Add Source**, then paste:

```
https://raw.githubusercontent.com/rkzofficial/ps5-payload-catalog/main/payloads.json
```

Icons are cached on the console for about a week. Use **Settings → Repository Cache → Clear Cache** to see icon changes sooner.

## Included payloads

<!-- payloads:start -->
| Payload | Version | Category | Description |
| :--- | :--- | :--- | :--- |
| [ps5-discord-ng](https://github.com/geodox/ps5-discord-ng) | `26.12.26a-beta` | Social | Native Discord enabler for Jailbroken PS5s |
| [ps5-wh-widgets](https://github.com/geodox/ps5-wh-widgets) | `26.12.22a-beta` | Utilities | Custom Welcome Hub Widget support for PS5 |
| [PBS-Payload](https://github.com/seregonwar/PBS-Payload) | `v0.4.0-beta.11` | Streaming | Playstation Broadcast Stream payload and browser viewer |
| [gk-lzp-lsfg 60hz](https://github.com/gangouskhan/gk-lzp-lsfg) | `v0.9` | Frame Generation | GTA VI 2× LSFG for jailbroken base PS5: 40–50% dynamic render scale, 40 FPS target, 4K/120 Hz VRR, SDR/10-bit; private Lossless.dll pack. |
| [gk-lzp-lsfg fidelity](https://github.com/gangouskhan/gk-lzp-lsfg) | `v0.9` | Frame Generation | GTA VI 2× LSFG for jailbroken base PS5: 40–50% dynamic render scale, 40 FPS target, 4K/120 Hz VRR, SDR/10-bit; private Lossless.dll pack. |
| [gk-lzp-lsfg](https://github.com/gangouskhan/gk-lzp-lsfg) | `v0.9` | Frame Generation | GTA VI 2× LSFG for jailbroken base PS5: 40–50% dynamic render scale, 40 FPS target, 4K/120 Hz VRR, SDR/10-bit; private Lossless.dll pack. |
| [LPZ-Framegen](https://github.com/Lilpez/LPZ-Framegen) | `v2.0` | Frame Generation | Frame generation for PPSA38500 on a jailbroken PS5: 30 -> 60 FPS with MihawkGen + Guard and Lossless Scaling! |
| [GTA6-FM gta6fm](https://github.com/mastersword64/GTA6-FM) | `v3.0` | Game Mods | Custom internet radio & local music player for GTA VI on jailbroken PS5. Injects a Custom station into the game's radio wheel. |
| [GTA6-FM ps5-fg-custom](https://github.com/mastersword64/GTA6-FM) | `v3.0` | Game Mods | Custom internet radio & local music player for GTA VI on jailbroken PS5. Injects a Custom station into the game's radio wheel. |
| [GTA6-FM ps5fm-autopause-fix](https://github.com/mastersword64/GTA6-FM) | `v3.0` | Game Mods | Custom internet radio & local music player for GTA VI on jailbroken PS5. Injects a Custom station into the game's radio wheel. |
| [GTA6-FM ps5fmshelluifix](https://github.com/mastersword64/GTA6-FM) | `v3.0` | Game Mods | Custom internet radio & local music player for GTA VI on jailbroken PS5. Injects a Custom station into the game's radio wheel. |
| [VI-Patch](https://github.com/ZiZc3/VI-Patch) | `v1.9.5` | Game Mods | Patches for GTA VI (PPSA38500): FPS unlock, 60/40 FPS modes, 1080p/720p rendering and more. |
| [ps5-fgng](https://github.com/Swordpdf/ps5-fgng) | `v0.9` | Frame Generation | FGNG (FrameGen NextGeneration): frame generation for PS5 and PS5 Pro. 30 → 60, 40 → 120 and 60 → 120, set from the game's own menu or your phone. |
| [nexHEN](https://github.com/ItsJokerZz/nexHEN) | `v1.50` | Homebrew | A homebrew enabler for PS4 and PS5 with various features built from the ground up thanks to open source projects. |
| [radio305-ps5](https://github.com/ZackBeal/radio305-ps5) | `v1.1.0-alpha.1` | Game Mods | Custom radio for GTA VI on PS5. Play local music, USB folders or Spotify through the in-game radio wheel. |
<!-- payloads:end -->

## Adding a payload

Add an entry to `sources.json`. Only `repo` is required.

| Field | Description |
| :--- | :--- |
| `repo` | GitHub `owner/name`. |
| `category` | Group shown in Payload Manager. Defaults to `Uncategorized`. |
| `asset` | Regex selecting release files. Defaults to `\.elf$`; each match in the release becomes its own entry. |
| `prerelease` | Set `false` to ignore pre-releases. Included by default. |
| `name`, `id`, `description` | Override the values taken from the GitHub repo. |
| `label` | Text on the generated badge icon. Defaults to the first 4 letters of the repo name. |
| `icon` | Image URL, or a path in this repo such as `icons/discord.svg`. PNG, JPEG or SVG; replaces the badge. |

Example:

```json
{"repo": "seregonwar/PBS-Payload", "category": "Streaming", "asset": "-ps5\\.elf$"}
```

Pushing a change to `sources.json`, `build.py` or `icons/` triggers a rebuild. The Action can also be run manually from the Actions tab.

## How it works

For each repo, `build.py` picks the most recently published non-draft release that has a matching file, and writes:

- `payloads.json`: download URL, version, date, SHA-256 checksum (from GitHub's asset digest), description, README link.
- `icons.json`: 128×128 icons as data URIs, as required by Payload Manager.

If GitHub can't be reached for a repo, its previous entry and icon are kept rather than dropped.

Run it locally:

```bash
pip install pillow
GITHUB_TOKEN=$(gh auth token) python3 build.py
```

## Credits

Payloads belong to their authors; this repo only links to their official GitHub releases. The Discord icon is from [Simple Icons](https://simpleicons.org) (CC0); Discord is a trademark of Discord Inc.
