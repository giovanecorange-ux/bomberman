[app]
title = TimerUssr
package.name = timerussr
package.domain = org.corange
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3,wav,json
version = 1.0
requirements = python3,kivy==2.3.0
orientation = portrait
fullscreen = 0

# ICONE - TIMERUSSR
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png

android.api = 33
android.minapi = 24
android.ndk = 25b
android.sdk = 33
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
p4a.branch = v2024.01.21
# PERMISSÕES PRA FAZER O QUE TU PEDIU: abrir após reiniciar, tela por cima (Sleep), ver app aberto, matar WhatsApp
android.permissions = INTERNET, RECEIVE_BOOT_COMPLETED, SYSTEM_ALERT_WINDOW, PACKAGE_USAGE_STATS, KILL_BACKGROUND_PROCESSES, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
