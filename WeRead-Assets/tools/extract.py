#!/usr/bin/env python3
"""微信读书素材提取器（可重复运行）。

子命令：
  fonts-list   拉取字体列表 API，打印清单 / 存快照
  font <id>    下载并解包指定字体（font 字段，如 syht）到 out/
  backgrounds  下载 4 套阅读背景 zip 并解包到 out/
  embedded     从 APK 解出内嵌字体 + CSS + 预览条带到 out/

用法：
  python3 extract.py fonts-list [--save]
  python3 extract.py font syht
  python3 extract.py backgrounds
  python3 extract.py embedded /path/to/微信读书_10.3.1.apk

契约：纯标准库；只写当前目录 out/；网络失败抛错，不静默吞异常。
"""
import os, sys, json, zipfile, subprocess, urllib.request, shutil

FONT_LIST_API = "https://weread.qq.com/feconfig/font/list?type=android"
CDN_FONT = "https://cdn.weread.qq.com/app/assets/app_fonts_new/{font}.zip"
CDN_BG = "https://cdn.weread.qq.com/app/assets/reader/{name}.zip"
BG_ZIPS = {
    "paper": "reader_bg_image_paper",
    "sky": "reader_bg_image_sky",
    "sand": "reader_bg_image_sand_android_v2",  # v2: dark 图 2024-12 版
    "moon": "reader_bg_image_moon",
}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")


def get(url, dest):
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    print(f"[GET] {url}")
    with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return dest


def unzip_junk_free(zpath, out, patterns=("*.ttf", "*.otf", "*.TTF", "*.jpg")):
    os.makedirs(out, exist_ok=True)
    with zipfile.ZipFile(zpath) as z:
        for i in z.infolist():
            n = i.filename
            if n.startswith("__MACOSX/") or "/._" in n or n.endswith("/"):
                continue
            if patterns and not any(n.lower().endswith(p.lstrip("*").lower()) for p in patterns):
                continue
            data = z.read(i)
            with open(os.path.join(out, os.path.basename(n)), "wb") as f:
                f.write(data)


def fonts_list(save=False):
    raw = get(FONT_LIST_API, os.path.join(ROOT, "docs", "_tmp_font_list.json"))
    d = json.load(open(raw, encoding="utf-8"))
    items = d["items"]
    print(f"共 {len(items)} 款字体\nfont | fontName | suffix | zipSize | url")
    for x in items:
        print(x.get("font"), "|", x.get("fontName"), "|", x.get("suffix"),
              "|", x.get("zipSize"), "|", x.get("url") or "(内置)")
    if save:
        dst = os.path.join(ROOT, "docs", "font_list_snapshot.json")
        shutil.move(raw, dst)
        print("saved:", dst)
    else:
        os.remove(raw)


def font_by_id(fid):
    tmp = os.path.join(ROOT, "docs", "_tmp_font_list.json")
    get(FONT_LIST_API, tmp)
    items = json.load(open(tmp, encoding="utf-8"))["items"]
    os.remove(tmp)
    hit = [x for x in items if x.get("font") == fid]
    if not hit:
        raise SystemExit(f"字体 id 不存在: {fid}")
    x = hit[0]
    if not x.get("url"):
        raise SystemExit(f"{fid} 无 CDN 地址（内置字体）: {x.get('fontName')}")
    z = os.path.join(OUT, "_zips", f"{fid}.zip")
    get(x["url"], z)
    size = os.path.getsize(z)
    print(f"zipSize: 实际={size} API={x['zipSize']} {'OK' if size==x['zipSize'] else 'MISMATCH'}")
    unzip_junk_free(z, os.path.join(OUT, "fonts"))
    print("解包到", os.path.join(OUT, "fonts"))


def backgrounds():
    for key, name in BG_ZIPS.items():
        z = os.path.join(OUT, "_zips", f"{name}.zip")
        get(CDN_BG.format(name=name), z)
        unzip_junk_free(z, os.path.join(OUT, "backgrounds", key), patterns=("*.jpg",))
    print("解包到", os.path.join(OUT, "backgrounds"))


def embedded(apk):
    if not os.path.isfile(apk):
        raise SystemExit(f"APK 不存在: {apk}")
    dst = os.path.join(OUT, "embedded")
    os.makedirs(dst, exist_ok=True)
    members = []
    with zipfile.ZipFile(apk) as z:
        for n in z.namelist():
            if (n.startswith("assets/fonts/") or n.startswith("assets/theme/")
                    or n.startswith("assets/assets/raw/") or "/drawable-" in n
                    and n.endswith(".png") and "reading_bg" in n):
                members.append(n)
        z.extractall(dst, members=members)
    print(f"解出 {len(members)} 个内嵌文件到 {dst}")


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd = sys.argv[1]
    if cmd == "fonts-list":
        fonts_list("--save" in sys.argv)
    elif cmd == "font" and len(sys.argv) > 2:
        font_by_id(sys.argv[2])
    elif cmd == "backgrounds":
        backgrounds()
    elif cmd == "embedded" and len(sys.argv) > 2:
        embedded(sys.argv[2])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
