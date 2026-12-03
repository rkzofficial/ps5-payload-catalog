import base64
import hashlib
import html
import io
import json
import mimetypes
import os
import re
import sys
import urllib.request

from PIL import Image, ImageOps

API = "https://api.github.com"
MAX_ICON_CHARS = 12_288


def gh(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json"})
    if token := os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def data_uri(mime, data):
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def icon(url):
    if url.startswith(("http://", "https://")):
        with urllib.request.urlopen(url, timeout=30) as r:
            data, mime = r.read(), r.headers.get_content_type()
    else:
        with open(url, "rb") as f:
            data, mime = f.read(), mimetypes.guess_type(url)[0]
    if mime == "image/svg+xml":
        candidates = [data_uri(mime, data)]
    else:
        img = ImageOps.pad(Image.open(io.BytesIO(data)).convert("RGBA"), (128, 128), Image.LANCZOS, color=(0, 0, 0, 0))
        buf = io.BytesIO()
        img.save(buf, "PNG", optimize=True)
        candidates = [data_uri("image/png", buf.getvalue())]
        flat = Image.new("RGB", img.size, (24, 24, 24))
        flat.paste(img, mask=img)
        for quality in (85, 70, 55, 40):
            buf = io.BytesIO()
            flat.save(buf, "JPEG", quality=quality, optimize=True)
            candidates.append(data_uri("image/jpeg", buf.getvalue()))
    for uri in candidates:
        if len(uri) <= MAX_ICON_CHARS:
            return uri
    raise ValueError(f"icon too large: {url}")


def badge(label, seed):
    hue = int(hashlib.sha256(seed.encode()).hexdigest(), 16) % 360
    font_size = {1: 64, 2: 56, 3: 44}.get(len(label), 34)
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' width='128' height='128'>"
        f"<rect width='128' height='128' rx='24' fill='hsl({hue},55%,40%)'/>"
        f"<text x='64' y='64' dy='.35em' font-family='Arial,sans-serif' font-size='{font_size}'"
        f" font-weight='bold' fill='#fff' text-anchor='middle'>{html.escape(label)}</text></svg>"
    )
    return data_uri("image/svg+xml", svg.encode())


def readme_url(repo):
    try:
        return gh(f"/repos/{repo}/readme")["download_url"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def entries(src):
    repo = src["repo"]
    pattern = re.compile(src.get("asset", r"\.elf$"))
    meta = gh(f"/repos/{repo}")
    readme = readme_url(repo)
    # /releases/latest skips pre-releases, and many PS5 payloads only ship pre-releases;
    # the list endpoint isn't reliably date-ordered, so sort explicitly
    releases = [r for r in gh(f"/repos/{repo}/releases?per_page=30") if not r["draft"]]
    releases.sort(key=lambda r: r["published_at"], reverse=True)
    if not src.get("prerelease", True):
        releases = [r for r in releases if not r["prerelease"]]
    for rel in releases:
        assets = [a for a in rel["assets"] if pattern.search(a["name"])]
        if not assets:
            continue
        for a in assets:
            stem = a["name"].rsplit(".", 1)[0]
            base = meta["name"]
            variant = stem[len(base):].strip("-_ ") if stem.lower().startswith(base.lower()) else stem
            name = src.get("name") or (base if len(assets) == 1 or not variant else f"{base} {variant}")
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
                **({"details_url": readme} if readme else {}),
                "source": meta["html_url"],
                "icon_key": src["repo"].lower(),
            }
        return
    print(f"warning: no matching asset in recent releases of {repo}", file=sys.stderr)


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def update_readme(payloads):
    def cell(text):
        return text.replace("|", "\\|").replace("\n", " ")

    rows = ["| Payload | Version | Category | Description |", "| :--- | :--- | :--- | :--- |"]
    for p in payloads:
        name, desc = cell(p["name"]), cell(p["description"])
        rows.append(f"| [{name}]({p['source']}) | `{p['version']}` | {p['category']} | {desc} |")
    table = "\n".join(rows)
    with open("README.md") as f:
        readme = f.read()
    readme = re.sub(
        r"(<!-- payloads:start -->\n).*?(<!-- payloads:end -->)",
        lambda m: f"{m[1]}{table}\n{m[2]}",
        readme,
        flags=re.DOTALL,
    )
    with open("README.md", "w") as f:
        f.write(readme)


def main():
    with open("sources.json") as f:
        sources = json.load(f)
    previous = load("payloads.json").get("payloads", [])
    previous_icons = load("icons.json").get("icons", {})
    payloads, icons = [], {}
    for src in sources:
        key = src["repo"].lower()
        try:
            payloads.extend(entries(src))
        except Exception as e:
            print(f"warning: {src['repo']}: {e}; keeping previous entries", file=sys.stderr)
            url = f"https://github.com/{key}"
            payloads.extend(p for p in previous if p.get("source", "").lower() == url)
        try:
            label = src.get("label") or src["repo"].split("/")[1][:4].upper()
            icons[key] = icon(src["icon"]) if "icon" in src else badge(label, key)
        except Exception as e:
            print(f"warning: {src['repo']} icon: {e}", file=sys.stderr)
            if key in previous_icons:
                icons[key] = previous_icons[key]
    name = os.environ.get("CATALOG_NAME", "My PS5 Payloads")
    save("payloads.json", {"name": name, "icons_url": "icons.json", "payloads": payloads})
    save("icons.json", {"icons": icons})
    update_readme(payloads)
    print(f"{len(payloads)} payloads")


if __name__ == "__main__":
    main()
