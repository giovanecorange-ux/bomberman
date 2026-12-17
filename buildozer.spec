[app]
title = ADM Lar
package.name = admlar
package.domain = org.corange.admlar
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,ico,db,txt
source.exclude_exts = spec
version = 1.0
requirements = hostpython3==3.11.8,python3==3.11.8,kivy==2.3.1,sqlite3,android
orientation = portrait
icon.filename = %(source.dir)s/icone.png
presplash.filename = %(source.dir)s/icone.png
android.permissions = INTERNET
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.sdk_build_tools_version = 33.0.2
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
