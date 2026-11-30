[app]
title = Timer User
package.name = timeruser
package.domain = org.timeruser
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp3,wav,json,xml
version = 1.7
requirements = python3,kivy==2.3.0,pyjnius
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

android.permissions = INTERNET, RECEIVE_BOOT_COMPLETED, SYSTEM_ALERT_WINDOW, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, FOREGROUND_SERVICE, FOREGROUND_SERVICE_DATA_SYNC, POST_NOTIFICATIONS, REORDER_TASKS, WAKE_LOCK, REQUEST_IGNORE_BATTERY_OPTIMIZATIONS, BIND_DEVICE_ADMIN

# SE VOCÊ NÃO TEM ESSAS PASTAS, COMENTA ESSAS 2 LINHAS
# android.add_src = java/
# android.add_resources = templates/res/

android.manifest.additions = <receiver android:name="org.timeruser.TimerBootReceiver" android:enabled="true" android:exported="true"><intent-filter android:priority="1000"><action android:name="android.intent.action.BOOT_COMPLETED"/><action android:name="android.intent.action.QUICKBOOT_POWERON"/><action android:name="android.intent.action.MY_PACKAGE_REPLACED"/></intent-filter></receiver><receiver android:name="org.timeruser.TimerAdminReceiver" android:permission="android.permission.BIND_DEVICE_ADMIN" android:exported="true"><meta-data android:name="android.app.device_admin" android:resource="@xml/device_admin" /><intent-filter><action android:name="android.app.action.DEVICE_ADMIN_ENABLED" /></intent-filter></receiver>

# CORRIGIDO: nome do serviço bate com o main.py
services = TimerService:service/main.py:foreground:sticky
android.foreground_service_types = dataSync
android.allow_backup = False
android.wakelock = True

[buildozer]
log_level = 2
warn_on_root = 1
