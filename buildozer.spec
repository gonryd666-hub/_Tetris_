[app]
title = Pixel Tetris
package.name = pixeltetris
package.domain = org.pixeltetris
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,pygame
orientation = portrait
fullscreen = 1
android.api = 30
android.minapi = 21
android.ndk = 21d
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
