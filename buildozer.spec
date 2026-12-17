[app]

# Nome que vai aparecer no celular, Giovane
title = ADM Lar

# Nome da pasta do app
package.name = admlar

# Pacote do app - tem que ser único, Giovane
package.domain = org.corange.admlar

# De onde vem o código
source.dir = .

# Arquivos que vão junto pro celular, Giovane
source.include_exts = py,png,jpg,kv,atlas,ico,db,txt
source.exclude_exts = spec

# Versão do app
version = 1.0
version.regex = __version__ = ['"](.*)['"]
version.filename = %(source.dir)s/main.py

# O que o app precisa pra rodar, Giovane
requirements = python3,kivy,sqlite3

# Orientação do celular - de pé, Giovane
orientation = portrait

# Ícone do ADM Lar, Giovane
icon.filename = %(source.dir)s/icon.png

# Presplash - a tela que aparece enquanto abre
presplash.filename = %(source.dir)s/icon.png

# Permissões - não precisa de internet, Giovane
android.permissions = INTERNET

# API do Android
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33

# Arquitetura - a maioria dos celulares, Giovane
android.archs = arm64-v8a,armeabi-v7a

# Pra não dar erro de memória, Giovane
android.allow_backup = True

[buildozer]

log_level = 2
warn_on_root = 1
