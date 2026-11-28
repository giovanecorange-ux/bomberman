title = Timer User
package.name = timeruser
package.domain = org.timeruser

source.include_exts = py,png,jpg,kv,atlas
version = 1.1
requirements = python3,kivy

orientation = portrait
fullscreen = 0

# Permissões pra travar internet e voltar pra frente
android.permissions = ACCESS_WIFI_STATE, CHANGE_WIFI_STATE, ACCESS_NETWORK_STATE, CHANGE_NETWORK_STATE, FOREGROUND_SERVICE, REORDER_TASKS, SYSTEM_ALERT_WINDOW
android.api = 33
android.minapi = 21
android.ndk = 25b
p4a.branch = master
