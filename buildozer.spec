[app]
title = VidGrab Pro
package.name = vidgrabpro
package.domain = org.vidgrab
source.dir = .
source.exts = py,png,jpg,kv,atlas
version = 2.5
requirements = python3,kivy,yt-dlp,certifi,urllib3,idna,charset-normalizer,requests
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1