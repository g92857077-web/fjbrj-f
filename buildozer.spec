[app]
title = Focus & Wellness
package.name = focuswellness
package.domain = org.jon
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 0.1

# NOTE: if your old spec had a different requirements line (e.g. a pinned
# python3 / kivy version), keep the old one. This is the standard default.
requirements = python3,kivy

icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png
icon.adaptive_foreground.filename = %(source.dir)s/assets/icon_foreground.png
icon.adaptive_background.filename = %(source.dir)s/assets/icon.png

orientation = portrait
fullscreen = 0

# Vibration is used for the timer chime / eye reminder
android.permissions = VIBRATE

android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
