#!/usr/bin/env python3
"""Actualiza JT Source con las últimas versiones oficiales de sus apps."""
import json, urllib.request

UPSTREAMS = {
    "cz.kolbi.wqfiles": "https://raw.githubusercontent.com/kolbicz/WQFiles/main/source.json",
    "com.henge.app": "https://raw.githubusercontent.com/Leviidev/Henge/main/repo.json",
    "com.stik.stikdebug": "https://stikdebug.xyz/index.json",
    "app.local.iPadn": "https://raw.githubusercontent.com/mengangs/ipadn/main/altstore-source.json",
    "com.imxieyi.andarium": "https://raw.githubusercontent.com/imxieyi/Kernarium/main/sideload/source.json",
    "com.kdt.livecontainer": "https://github.com/LiveContainer/LiveContainer/releases/download/1.0/apps.json",
    "thewonderofyou.Feather": "https://raw.githubusercontent.com/khcrysalis/Feather/main/app-repo.json",
    "com.utmapp.UTM": "https://alt.getutm.app",
    "org.provenance-emu.provenance": "https://provenance-emu.com/apps.json",
}

# Apps sin fuente oficial: se revisan sus releases de GitHub
GITHUB_RELEASES = {
    "me.ssus.gestaltedit": "frs0n/GestaltEdit",
    "com.huami.gestultx": "huami1314/GestaltX",
    "com.rileytestut.Delta": "rileytestut/Delta",
    "com.oatmealdome.dolphinios-njb": "OatmealDome/dolphin-ios",
    "org.ppsspp.ppsspp-free": "hrydgard/ppsspp",
    "stream.yattee.app": "yattee/yattee",
}

with open("source.json", encoding="utf-8") as f:
    mine = json.load(f)

changed = False
for bundle_id, url in UPSTREAMS.items():
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (jt-source-updater)"})
    with urllib.request.urlopen(req) as r:
        upstream = json.load(r)
    up_app = next(a for a in upstream["apps"] if a["bundleIdentifier"] == bundle_id)
    latest = up_app["versions"][0]
    for app in mine["apps"]:
        if app["bundleIdentifier"] == bundle_id:
            current = app["versions"][0]["version"]
            if current != latest["version"]:
                app["versions"] = [latest]
                changed = True
                print(f"{app['name']}: {current} -> {latest['version']}")
            else:
                print(f"{app['name']}: sin cambios ({current})")

for bundle_id, repo in GITHUB_RELEASES.items():
    req = urllib.request.Request(
        f"https://api.github.com/repos/{repo}/releases?per_page=1",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
    )
    with urllib.request.urlopen(req) as r:
        release = json.load(r)[0]
    version = release["tag_name"].lstrip("v")
    ipa = next(a for a in release["assets"] if a["name"].endswith(".ipa"))
    for app in mine["apps"]:
        if app["bundleIdentifier"] == bundle_id:
            current = app["versions"][0]["version"]
            if current != version:
                old = app["versions"][0]
                app["versions"] = [{
                    "version": version,
                    "buildVersion": old.get("buildVersion", "1"),
                    "date": release["published_at"][:10],
                    "size": ipa["size"],
                    "downloadURL": ipa["browser_download_url"],
                    "localizedDescription": old.get("localizedDescription", ""),
                    "minOSVersion": old.get("minOSVersion", "26.0"),
                }]
                changed = True
                print(f"{app['name']}: {current} -> {version}")
            else:
                print(f"{app['name']}: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)


# MeloNX publica en Starforgejo (Forgejo), no en GitHub
req = urllib.request.Request(
    "https://starforgejo.dev/api/v1/repos/projects/MeloNX/releases?limit=1",
    headers={"User-Agent": "jt-source-updater"},
)
with urllib.request.urlopen(req) as r:
    release = json.load(r)[0]
version = release["tag_name"].lstrip("v")
ipa = next(a for a in release["assets"] if a["name"].endswith(".ipa"))
for app in mine["apps"]:
    if app["bundleIdentifier"] == "com.stossy11.MeloNX":
        current = app["versions"][0]["version"]
        if current != version:
            # No se actualiza solo: el enlace oficial tiene anti-bots y
            # SideStore no puede bajarlo. Hay que subir un mirror nuevo
            # a las releases de jt-source y apuntar la fuente ahi.
            print(f"MeloNX: hay version nueva {version} (actual {current}); falta mirror manual")
        else:
            print(f"MeloNX: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)
    print("source.json actualizado")

# RetroArch se publica en el buildbot de Libretro, no en GitHub releases
req = urllib.request.Request(
    "https://api.github.com/repos/libretro/RetroArch/releases?per_page=1",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
)
with urllib.request.urlopen(req) as r:
    latest = json.load(r)[0]["tag_name"].lstrip("v")
for app in mine["apps"]:
    if app["bundleIdentifier"] == "com.libretro.RetroArch":
        current = app["versions"][0]["version"]
        if current != latest:
            print(f"RetroArch: hay version nueva {latest} (actual {current}); actualizar enlace del buildbot")
        else:
            print(f"RetroArch: sin cambios ({current})")

# VLC se publica en los servidores de VideoLAN
import re
req = urllib.request.Request("https://get.videolan.org/vlc-iOS/", headers={"User-Agent": "jt-source-updater"})
with urllib.request.urlopen(req) as r:
    versions = re.findall(r'href="(3\.\d+\.\d+)/"', r.read().decode("utf-8", "ignore"))
latest = sorted(versions, key=lambda v: [int(x) for x in v.split(".")])[-1]
for app in mine["apps"]:
    if app["bundleIdentifier"] == "org.videolan.vlc-ios":
        current = app["versions"][0]["version"]
        if current != latest:
            print(f"VLC: hay version nueva {latest} (actual {current}); actualizar enlace de VideoLAN")
        else:
            print(f"VLC: sin cambios ({current})")

# iSH publica su fuente oficial en formato antiguo (sin lista de versiones)
req = urllib.request.Request("https://ish.app/altstore.json", headers={"User-Agent": "jt-source-updater"})
with urllib.request.urlopen(req) as r:
    ish = json.load(r)["apps"][0]
for app in mine["apps"]:
    if app["bundleIdentifier"] == "app.ish.iSH":
        current = app["versions"][0]["version"]
        if current != ish["version"]:
            old = app["versions"][0]
            app["versions"] = [{
                "version": ish["version"],
                "buildVersion": ish["version"].split()[-1],
                "date": ish["versionDate"][:10],
                "localizedDescription": old.get("localizedDescription", ""),
                "downloadURL": ish["downloadURL"],
                "size": ish["size"],
                "minOSVersion": old.get("minOSVersion", "14.0"),
            }]
            changed = True
            print(f"iSH: {current} -> {ish['version']}")
        else:
            print(f"iSH: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)

# SideStore: ultima version estable (sin nightly ni alpha)
req = urllib.request.Request(
    "https://api.github.com/repos/SideStore/SideStore/releases?per_page=10",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
)
with urllib.request.urlopen(req) as r:
    releases = json.load(r)
stable = next(r for r in releases if r["tag_name"][0].isdigit() and "alpha" not in r["tag_name"] and "beta" not in r["tag_name"])
version = stable["tag_name"].lstrip("v")
ipa = next(a for a in stable["assets"] if a["name"] == "SideStore.ipa")
for app in mine["apps"]:
    if app["bundleIdentifier"] == "com.SideStore.SideStore":
        current = app["versions"][0]["version"]
        if current != version:
            old = app["versions"][0]
            app["versions"] = [{
                "version": version,
                "buildVersion": old.get("buildVersion", "1"),
                "date": stable["published_at"][:10],
                "localizedDescription": old.get("localizedDescription", ""),
                "downloadURL": ipa["browser_download_url"],
                "size": ipa["size"],
                "minOSVersion": old.get("minOSVersion", "14.0"),
            }]
            changed = True
            print(f"SideStore: {current} -> {version}")
        else:
            print(f"SideStore: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)

# Flappy Bird: fuente comunitaria oficial de SideStore
req = urllib.request.Request("https://community-apps.sidestore.io/sidecommunity.json", headers={"User-Agent": "jt-source-updater"})
with urllib.request.urlopen(req) as r:
    community = json.load(r)
fb = next(a for a in community["apps"] if a["bundleIdentifier"] == "org.brandonplank.flappybird")
for app in mine["apps"]:
    if app["bundleIdentifier"] == "org.brandonplank.flappybird":
        current = app["versions"][0]["version"]
        if current != fb["version"]:
            old = app["versions"][0]
            app["versions"] = [{
                "version": fb["version"],
                "buildVersion": old.get("buildVersion", "1"),
                "date": fb["versionDate"][:10],
                "localizedDescription": old.get("localizedDescription", ""),
                "downloadURL": fb["downloadURL"],
                "size": fb["size"],
                "minOSVersion": old.get("minOSVersion", "13.0"),
            }]
            changed = True
            print(f"Flappy Bird: {current} -> {fb['version']}")
        else:
            print(f"Flappy Bird: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)

# AltStore: fuente oficial
req = urllib.request.Request("https://apps.altstore.io", headers={"User-Agent": "jt-source-updater"})
with urllib.request.urlopen(req) as r:
    altstore = json.load(r)
alt = next(a for a in altstore["apps"] if a["bundleIdentifier"] == "com.rileytestut.AltStore")
for app in mine["apps"]:
    if app["bundleIdentifier"] == "com.rileytestut.AltStore":
        current = app["versions"][0]["version"]
        latest = alt["versions"][0]
        if current != latest["version"]:
            old = app["versions"][0]
            app["versions"] = [{
                "version": latest["version"],
                "buildVersion": old.get("buildVersion", "1"),
                "date": latest["date"][:10],
                "localizedDescription": old.get("localizedDescription", ""),
                "downloadURL": latest["downloadURL"],
                "size": latest["size"],
                "minOSVersion": latest.get("minOSVersion", old.get("minOSVersion", "17.4")),
            }]
            changed = True
            print(f"AltStore: {current} -> {latest['version']}")
        else:
            print(f"AltStore: sin cambios ({current})")

# SparseBox: releases de GitHub
req = urllib.request.Request(
    "https://api.github.com/repos/khanhduytran0/SparseBox/releases?per_page=1",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
)
with urllib.request.urlopen(req) as r:
    release = json.load(r)[0]
version = release["tag_name"].lstrip("v")
ipa = next(a for a in release["assets"] if a["name"].endswith(".ipa"))
for app in mine["apps"]:
    if app["bundleIdentifier"] == "com.kdt.sparsebox":
        current = app["versions"][0]["version"]
        if current != version:
            old = app["versions"][0]
            app["versions"] = [{
                "version": version,
                "buildVersion": old.get("buildVersion", "1"),
                "date": release["published_at"][:10],
                "localizedDescription": old.get("localizedDescription", ""),
                "downloadURL": ipa["browser_download_url"],
                "size": ipa["size"],
                "minOSVersion": old.get("minOSVersion", "16.0"),
            }]
            changed = True
            print(f"SparseBox: {current} -> {version}")
        else:
            print(f"SparseBox: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)

# Erosion: releases de GitHub
req = urllib.request.Request(
    "https://api.github.com/repos/jailbreakdotparty/Erosion/releases?per_page=1",
    headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
)
with urllib.request.urlopen(req) as r:
    release = json.load(r)[0]
version = release["tag_name"].lstrip("v")
ipa = next(a for a in release["assets"] if a["name"].endswith(".ipa"))
for app in mine["apps"]:
    if app["bundleIdentifier"] == "com.jbdotparty.Erosion":
        current = app["versions"][0]["version"]
        if current != version:
            old = app["versions"][0]
            app["versions"] = [{
                "version": version,
                "buildVersion": old.get("buildVersion", "1"),
                "date": release["published_at"][:10],
                "localizedDescription": old.get("localizedDescription", ""),
                "downloadURL": ipa["browser_download_url"],
                "size": ipa["size"],
                "minOSVersion": old.get("minOSVersion", "26.0"),
            }]
            changed = True
            print(f"Erosion: {current} -> {version}")
        else:
            print(f"Erosion: sin cambios ({current})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)

# Facet: releases de GitHub (aislado: si falla, el resto sigue)
try:
    req = urllib.request.Request(
        "https://api.github.com/repos/huami1314/Facet/releases?per_page=1",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
    )
    with urllib.request.urlopen(req) as r:
        release = json.load(r)[0]
    version = release["tag_name"].lstrip("v")
    ipa = next(a for a in release["assets"] if a["name"].startswith("Facet_") and a["name"].endswith(".ipa"))
    for app in mine["apps"]:
        if app["bundleIdentifier"] == "com.huami.facet":
            current = app["versions"][0]["version"]
            if current != version:
                old = app["versions"][0]
                app["versions"] = [{
                    "version": version,
                    "buildVersion": old.get("buildVersion", "1"),
                    "date": release["published_at"][:10],
                    "localizedDescription": old.get("localizedDescription", ""),
                    "downloadURL": ipa["browser_download_url"],
                    "size": ipa["size"],
                    "minOSVersion": old.get("minOSVersion", "26.0"),
                }]
                changed = True
                print(f"Facet: {current} -> {version}")
            else:
                print(f"Facet: sin cambios ({current})")
except Exception as e:
    print(f"Facet: se salta por ahora ({e})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)

# JT Files: releases de GitHub de Jeremy
# El repo de la app fue borrado el 2026-12-21: si no responde, se salta
# esta app y el resto de la fuente se actualiza igual.
try:
    req = urllib.request.Request(
        "https://api.github.com/repos/Zeus-JT/jt-files/releases?per_page=1",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "jt-source-updater"},
    )
    with urllib.request.urlopen(req) as r:
        releases = json.load(r)
    if releases:
        release = releases[0]
        version = release["tag_name"].lstrip("v")
        ipa = next(a for a in release["assets"] if a["name"].endswith(".ipa"))
        for app in mine["apps"]:
            if app["bundleIdentifier"] == "com.zeusjt.jtfiles":
                current = app["versions"][0]["version"]
                if current != version:
                    old = app["versions"][0]
                    app["versions"] = [{
                        "version": version,
                        "buildVersion": old.get("buildVersion", "1"),
                        "date": release["published_at"][:10],
                        "localizedDescription": old.get("localizedDescription", ""),
                        "downloadURL": ipa["browser_download_url"],
                        "size": ipa["size"],
                        "minOSVersion": old.get("minOSVersion", "17.0"),
                    }]
                    changed = True
                    print(f"JT Files: {current} -> {version}")
                else:
                    print(f"JT Files: sin cambios ({current})")
except Exception as e:
    print(f"JT Transfer: se salta por ahora ({e})")

if changed:
    with open("source.json", "w", encoding="utf-8") as f:
        json.dump(mine, f, ensure_ascii=False, indent=2)
