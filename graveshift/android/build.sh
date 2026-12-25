#!/bin/sh
# Builds graveshift.apk. Needs: aapt apksigner zipalign dalvik-exchange android-sdk-platform-23 and a JDK.
set -e
cd "$(dirname "$0")"
JAR=/usr/lib/android-sdk/platforms/android-23/android.jar
KEY=${KEYSTORE:-$HOME/.graveshift.keystore}
rm -rf build && mkdir -p build/classes
javac -nowarn --release 8 -cp $JAR -d build/classes src/com/graveshift/game/*.java
dalvik-exchange --dex --output=build/classes.dex build/classes
aapt package -f -M AndroidManifest.xml -S res -A ../www -I $JAR -F build/unsigned.apk
(cd build && aapt add unsigned.apk classes.dex >/dev/null)
zipalign -f 4 build/unsigned.apk build/aligned.apk
[ -f "$KEY" ] || keytool -genkeypair -keystore "$KEY" -storepass android -keypass android -alias key -keyalg RSA -keysize 2048 -validity 10000 -dname CN=Graveshift
apksigner sign --ks "$KEY" --ks-pass pass:android --out ../graveshift.apk build/aligned.apk
rm -rf build ../graveshift.apk.idsig
