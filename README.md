# DarGram

Патчи к официальному Telegram: при первом запуске приложение просит ввести
свои api_id и api_hash (их выдают на https://my.telegram.org/apps) и дальше
работает с ними.

В разделе «Настройки DarGram» (Android: Настройки > DarGram, Desktop:
Настройки > Настройки DarGram) есть переключатели:

- сохранять удалённые сообщения: они остаются в чате с пометкой «удалено» у времени (на Desktop до перезапуска)
- пересылать без автора (без «Переслано от»)
- скрывать «прочитано» и «печатает»
- скрывать истории, кнопку Premium и рекламу в каналах

Патчи:

- `patches/android.patch` для [DrKLO/Telegram](https://github.com/DrKLO/Telegram), коммит `4a0740dc2a41` (13.4.6)
- `patches/desktop.patch` для [telegramdesktop/tdesktop](https://github.com/telegramdesktop/tdesktop), тег `v7.5.3`

CI (`.github/workflows`) клонирует апстрим на этом коммите, применяет патч и собирает:

- Android: релизные варианты `TMessagesProj_App` (APK и AAB), `TMessagesProj_AppStandalone`, `TMessagesProj_AppHuawei` и бета `TMessagesProj_AppHockeyApp` (HA_public)
- Desktop: Linux x64, Windows x64, x86 и arm64, macOS (Release, без автообновления)

## Подпись Android

Без секретов APK подписываются открытым ключом апстрима
(`TMessagesProj/config/release.keystore`). Чтобы подписать своим ключом,
добавь в Settings > Secrets and variables > Actions:

- `ANDROID_KEYSTORE_BASE64`: keystore в base64 (`base64 -w0 my.keystore`)
- `ANDROID_KEYSTORE_PASSWORD`: пароль keystore
- `ANDROID_KEY_ALIAS`: алиас ключа
- `ANDROID_KEY_PASSWORD`: пароль ключа

Сборки macOS не подписаны: в первый раз приложение открывается через
правый клик > «Открыть».
