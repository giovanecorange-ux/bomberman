[app]
title = Timer User
package.name = timeruser
package.domain = org.timeruser
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3,wav,json,xml,java
version = 1.3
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

# CORRIGIDO: permissões que faltavam para não morrer em segundo plano
android.permissions = INTERNET, RECEIVE_BOOT_COMPLETED, SYSTEM_ALERT_WINDOW, PACKAGE_USAGE_STATS, KILL_BACKGROUND_PROCESSES, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, FOREGROUND_SERVICE, POST_NOTIFICATIONS, WAKE_LOCK, REORDER_TASKS, BIND_DEVICE_ADMIN, WRITE_SETTINGS, WRITE_SECURE_SETTINGS, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, USE_FULL_SCREEN_INTENT, SCHEDULE_EXACT_ALARM, RECEIVE_BOOT_COMPLETED, FOREGROUND_SERVICE_SPECIAL_USE

android.add_src = java/
android.add_resources = templates/

# Servico em segundo plano - fica rodando mesmo fechado
services = TimerUser:service/main.py:foreground:sticky

# CORRIGIDO: adicionado tipo do serviço para Android 14+ não matar
android.foreground_service_types = specialUse

# Receivers - faz ligar sozinho quando reiniciar o celular
android.receivers = org.timeruser.TimerBootReceiver, org.timeruser.TimerAdminReceiver

# CORRIGIDO: não deixa o Android fazer backup e restaurar config velha
android.allow_backup = False

# CORRIGIDO: mantém o app vivo mesmo com bateria otimizada
android.wakelock = True

[buildozer]
log_level = 2
warn_on_root = 1
