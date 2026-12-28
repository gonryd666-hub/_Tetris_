[app]
title = Pixel Tetris
package.name = pixeltetris
package.domain = org.pixeltetris
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,pygame-ce
p4a.local_recipes = ./p4a-recipes
orientation = portrait
fullscreen = 1
android.api = 30
android.minapi = 21
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
