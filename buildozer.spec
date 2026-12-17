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

# O que o app precisa pra rodar, Giovane - TRAVADO NO PYTHON 3.11, GIOVANE
requirements = python3==3.11.8,kivy==2.3.1,sqlite3

# Orientação do celular - de pé, Giovane
orientation = portrait

# Ícone do ADM Lar, Giovane
icon.filename = %(source.dir)s/icon.png

# Presplash - a tela que aparece enquanto abre
presplash.filename = %(source.dir)s/icon.png

# Permissões - não precisa de internet, Giovane
android.permissions = INTERNET

# API do Android - TRAVADO pra não dar erro, Giovane
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.sdk_build_tools_version = 33.0.2
android.accept_sdk_license = True

# Arquitetura - a maioria dos celulares, Giovane
android.archs = arm64-v8a,armeabi-v7a

# Pra não dar erro de memória, Giovane
android.allow_backup = True

[buildozer]

log_level = 2
warn_on_root = 1
