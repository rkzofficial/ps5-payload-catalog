import json
import os
import re
import sys
import urllib.request

API = "https://api.github.com"


def gh(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def entries(src):
    repo = src["repo"]
    pattern = re.compile(src.get("asset", r"\.elf$"))
    meta = gh(f"/repos/{repo}")
    # /releases/latest skips pre-releases, and many PS5 payloads only ship pre-releases
    releases = [r for r in gh(f"/repos/{repo}/releases?per_page=10") if not r["draft"]]
    if not src.get("prerelease", True):
        releases = [r for r in releases if not r["prerelease"]]
    for rel in releases:
        assets = [a for a in rel["assets"] if pattern.search(a["name"])]
        if not assets:
            continue
        for a in assets:
            stem = a["name"].rsplit(".", 1)[0]
            name = src.get("name") or (meta["name"] if len(assets) == 1 else stem)
            yield {
                "id": re.sub(r"[^a-z0-9._-]", "-", (src.get("id") or name).lower()),
                "name": name,
                "filename": a["name"],
                "url": a["browser_download_url"],
                "description": src.get("description") or meta.get("description") or "",
                "version": rel["tag_name"],
                "last_update": rel["published_at"][:10],
                "category": src.get("category", "Uncategorized"),
                "checksum": (a.get("digest") or "").removeprefix("sha256:"),
                "author": meta["owner"]["login"],
                "details_url": f"https://raw.githubusercontent.com/{repo}/{meta['default_branch']}/README.md",
                "source": meta["html_url"],
            }
        return
    print(f"warning: no matching asset in recent releases of {repo}", file=sys.stderr)


def main():
    with open("sources.json") as f:
        sources = json.load(f)
    payloads = []
    for src in sources:
        try:
            payloads.extend(entries(src))
        except Exception as e:
            print(f"warning: {src['repo']}: {e}", file=sys.stderr)
    with open("payloads.json", "w") as f:
        json.dump({"name": os.environ.get("CATALOG_NAME", "My PS5 Payloads"), "payloads": payloads}, f, indent=2)
        f.write("\n")
    print(f"{len(payloads)} payloads")


if __name__ == "__main__":
    main()
