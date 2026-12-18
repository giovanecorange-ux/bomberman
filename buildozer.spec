[app]
title = ADM Lar
package.name = admlar
package.domain = org.corange.admlar
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ico,db,txt
source.exclude_exts = spec
version = 1.0
requirements = hostpython3==3.11.8,python3==3.11.8,kivy==2.3.1,sqlite3,android,plyer
orientation = portrait
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png
android.permissions = INTERNET,POST_NOTIFICATIONS,SCHEDULE_EXACT_ALARM,USE_EXACT_ALARM,RECEIVE_BOOT_COMPLETED
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.sdk_build_tools_version = 33.0.2
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True

# Trava o python-for-android no develop - corrige o bug do pip
p4a.fork = kivy
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
