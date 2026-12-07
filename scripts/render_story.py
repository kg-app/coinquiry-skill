#!/usr/bin/env python3
"""Render a CoInquiry story spec into ONE self-contained HTML page.

Usage: render_story.py story.spec.json out.html [--hero image.jpg]
The page needs no agent and no server. Only the IBM Plex web fonts load from
Google Fonts when online; it falls back to system fonts offline.
"""
import argparse, base64, io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
sys.path.insert(0, HERE)
from validate_spec import validate  # noqa: E402


def js_str(s):
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("\r", "").replace("\n", " ")


def hero_data_uri(path):
    try:
        from PIL import Image
        im = Image.open(path).convert("L")
        im = im.resize((1300, max(1, int(1300 * im.size[1] / im.size[0]))))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=45, optimize=True)
        raw = buf.getvalue()
    except Exception:
        raw = open(path, "rb").read()
        if len(raw) > 600_000:
            print("warn: Pillow missing and hero image is large; page will be heavy", file=sys.stderr)
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("out")
    ap.add_argument("--hero", help="optional hero background image (rendered at ~5% opacity)")
    ap.add_argument("--no-validate", action="store_true")
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    if not a.no_validate:
        errs, warns = validate(spec)
        for w in warns:
            print("warn :", w)
        if errs:
            for e in errs:
                print("ERROR:", e)
            sys.exit("Spec invalid; fix the errors above, or pass --no-validate to override.")
    tpl = open(os.path.join(ASSETS, "template.html"), encoding="utf-8").read()
    logo = open(os.path.join(ASSETS, "logo.svg"), encoding="utf-8").read().strip()
    fw = open(os.path.join(ASSETS, "framework.svg"), encoding="utf-8").read().strip()
    fw = fw.replace('width="1200" height="1110"', "", 1)
    spec_json = json.dumps(spec, ensure_ascii=False).replace("</", "<\\/")
    hero = hero_data_uri(a.hero) if a.hero else (spec.get("hero_image") and hero_data_uri(spec["hero_image"])) or ""
    title = spec["meta"].get("title", "CoInquiry story").replace("<", "&lt;")
    out = (tpl.replace("__TITLE__", title).replace("__SPEC__", spec_json)
              .replace("__HERO__", hero).replace("__LOGO__", js_str(logo)).replace("__FW__", js_str(fw)))
    open(a.out, "w", encoding="utf-8").write(out)
    print(f"wrote {a.out} ({len(out)//1024} KB, {len(spec['questions'])} questions)")


if __name__ == "__main__":
    main()
