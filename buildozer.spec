[app]
title = Timer User
package.name = timeruser
package.domain = org.timeruser

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3,wav,json
version = 1.1
requirements = python3,kivy==2.3.0,pyjnius

orientation = portrait
fullscreen = 0

# ICONE
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png

android.api = 33
android.minapi = 24
android.ndk = 25b
android.sdk = 33
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
p4a.branch = v2024.01.21

# CORRIGIDO: permissões pra travar WiFi e não deixar minimizar
android.permissions = INTERNET, RECEIVE_BOOT_COMPLETED, SYSTEM_ALERT_WINDOW, PACKAGE_USAGE_STATS, KILL_BACKGROUND_PROCESSES, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, FOREGROUND_SERVICE, REORDER_TASKS

android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
