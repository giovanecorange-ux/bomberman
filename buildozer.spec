[app]
title = Timer User
package.name = bomberman
package.domain = org.timeruser
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3,wav,json,xml
version = 1.4
requirements = python3,kivy==2.3.0,pyjnius,android
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png
android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
p4a.branch = v2024.01.21
p4a.bootstrap = sdl2

android.permissions = INTERNET, RECEIVE_BOOT_COMPLETED, SYSTEM_ALERT_WINDOW, PACKAGE_USAGE_STATS, KILL_BACKGROUND_PROCESSES, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, FOREGROUND_SERVICE, FOREGROUND_SERVICE_DATA_SYNC, POST_NOTIFICATIONS, REORDER_TASKS, WRITE_SETTINGS, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, USE_FULL_SCREEN_INTENT, SCHEDULE_EXACT_ALARM

# TESTE - comentado pra isolar o erro
#android.add_src = java/
#android.add_resources = templates/res/
#services = TimerUser:service/main.py:foreground:sticky

android.foreground_service_types = dataSync

android.allow_backup = False
android.wakelock = True

[buildozer]
log_level = 2
warn_on_root = 1
