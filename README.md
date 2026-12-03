# ps5-payload-catalog

A custom source for [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager), generated from the GitHub releases of the payloads listed in [`sources.json`](sources.json). A GitHub Action rebuilds it every 3 hours, so new releases show up without anyone publishing a catalog by hand.

## Add the source

In Payload Manager: **Settings → Manage Sources → Add Source**, then paste:

```
https://raw.githubusercontent.com/rkzofficial/ps5-payload-catalog/main/payloads.json
```

Icons are cached on the console for about a week. Use **Settings → Repository Cache → Clear Cache** to see icon changes sooner.

## Included payloads

See [`sources.json`](sources.json) for the list, and [`payloads.json`](payloads.json) for the current versions.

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
