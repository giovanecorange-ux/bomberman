[app]
title = Timer User
package.name = timeruser
package.domain = org.timeruser
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3,wav,json,xml,java
version = 1.4
requirements = python3,kivy==2.3.0,pyjnius
orientation = portrait
fullscreen = 0
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png
android.api = 33
android.minapi = 24
android.ndk = 25b
android.sdk = 33
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
p4a.branch = v2024.01.21

# CORRIGIDO 1.4: Adicionado BIND_ACCESSIBILITY_SERVICE + QUERY_ALL_PACKAGES para bloquear porno
android.permissions = INTERNET, RECEIVE_BOOT_COMPLETED, SYSTEM_ALERT_WINDOW, PACKAGE_USAGE_STATS, KILL_BACKGROUND_PROCESSES, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, FOREGROUND_SERVICE, POST_NOTIFICATIONS, WAKE_LOCK, REORDER_TASKS, BIND_DEVICE_ADMIN, WRITE_SETTINGS, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, USE_FULL_SCREEN_INTENT, SCHEDULE_EXACT_ALARM, BIND_ACCESSIBILITY_SERVICE, QUERY_ALL_PACKAGES

android.add_src = java/
android.add_resources = templates/

# CORRIGIDO 1.4: Serviço em segundo plano com nome certo
services = TimerUser:service/main.py:foreground:sticky

android.foreground_service_types = specialUse

# CORRIGIDO 1.4: Adicionado o serviço de acessibilidade aqui
android.receivers = org.timeruser.TimerBootReceiver, org.timeruser.TimerAdminReceiver
android.services = org.timeruser.TimerAccessibilityService

android.allow_backup = False
android.wakelock = True

# CORRIGIDO 1.4: Garante que o Android não mata o app
android.meta_data = android.app.lib_name=timeruser

[buildozer]
log_level = 2
warn_on_root = 1
