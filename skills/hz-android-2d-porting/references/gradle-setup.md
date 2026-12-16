# Gradle Setup for 2D Apps on Horizon OS

## Minimum SDK Configuration

Set `minSdk` to 29-34 ([full table](https://developers.meta.com/vr/resources/publish-mobile-manifest/#specs)). 2D-only apps can set `targetSdk` from 34 to 37; an app that adds Meta Spatial SDK must target 34. If you created your app before Jan 15, 2027, you can keep the target SDK you already submit with. `compileSdk` must be at least `targetSdk`. The sample is for Kotlin 2 and current AGP:

```kotlin
// app/build.gradle.kts
import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")       // omit on AGP 9+, which has built-in Kotlin
    id("org.jetbrains.kotlin.plugin.compose") // Kotlin 2 Compose compiler; replaces composeOptions
}

android {
    namespace = "com.example.myquestapp"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.example.myquestapp"
        minSdk = 29       // the docs ask for 29-34
        targetSdk = 36    // 2D-only apps: 34-37
        versionCode = 1
        versionName = "1.0.0"
    }

    buildFeatures {
        compose = true     // If using Jetpack Compose
        viewBinding = true // If using View Binding
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin {
    compilerOptions {
        jvmTarget = JvmTarget.JVM_17 // replaces android { kotlinOptions { jvmTarget } }
    }
}
```

Declare the Compose compiler plugin at the project level with your Kotlin version: `id("org.jetbrains.kotlin.plugin.compose") version "<kotlin-version>" apply false`.

## AndroidManifest.xml Configuration

### Required Entries

```xml
<?xml version="1.0" encoding="utf-8"?>
<!-- installLocation="auto" is required for Store upload -->
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    android:installLocation="auto">

    <!-- Remove permissions carried over from your original 2D app that are prohibited on Meta VR devices. Full list: https://developers.meta.com/vr/resources/permissions-prohibited/ -->

    <!-- Required permissions (request only what you need) -->
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />

    <!-- Declare optional features so the app installs even without them -->
    <uses-feature
        android:name="android.hardware.camera"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.telephony"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.nfc"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.location.gps"
        android:required="false" />

    <application
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.MyQuestApp">

        <!-- Target Meta VR devices -->
        <meta-data
            android:name="com.oculus.supportedDevices"
            android:value="quest2|questpro|quest3|quest3s|vrglasses" />

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:resizeableActivity="true"
            android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|density">

            <!-- Standard launcher intent filter -->
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
```

### Device Targeting Values

The `com.oculus.supportedDevices` meta-data accepts these values. Horizon OS reads it at launch: on a device the entry doesn't list, the app runs in compatibility mode.

| Value | Device |
|---|---|
| `quest2` | Meta Quest 2 |
| `quest3` | Meta Quest 3 |
| `quest3s` | Meta Quest 3S |
| `questpro` | Meta Quest Pro |
| `vrglasses` | Meta VR Glasses |

Combine with pipe (`|`) to target multiple devices. The Meta VR docs use `quest2|questpro|quest3|quest3s|vrglasses` as the default value, as the example above does. Before you submit, verify that the app meets the [Look and Pinch launch requirements](https://developers.meta.com/vr/documentation/android-apps/gaze-and-hands/) (summarized in the Compatibility Requirements reference) and passes in Meta Spatial Simulator's Look and Pinch mode.

### Debug-Only Local Networking

If a Meta VR panel app needs to talk to a local development backend over `http://`
or `ws://`, you may need explicit cleartext traffic or network security
configuration in debug builds. Without that, the app can look broken even
though the local service is running correctly.

Keep the allowance scoped to development builds and prefer `https://` and
`wss://` for release.

```xml
<application
    android:usesCleartextTraffic="true"
    android:networkSecurityConfig="@xml/network_security_config" />
```

## Dependencies

### Standard Android Dependencies (No Changes Needed)

Most standard Android libraries work on Horizon OS without modification:

```kotlin
// app/build.gradle.kts
dependencies {
    // AndroidX Core
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("androidx.activity:activity-ktx:1.8.2")

    // Material Design
    implementation("com.google.android.material:material:1.11.0")

    // Jetpack Compose (if using)
    implementation(platform("androidx.compose:compose-bom:<compose-bom-version>")) // maps to Compose 1.10.0+ for Look and Pinch
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.activity:activity-compose:1.8.2")

    // Lifecycle
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.7.0")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.7.0")

    // Navigation
    implementation("androidx.navigation:navigation-compose:2.7.6")

    // Networking
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("com.squareup.retrofit2:retrofit:2.9.0")

    // Image loading
    implementation("io.coil-kt:coil-compose:2.5.0")
}
```

### Optional: Meta Spatial SDK

If you want to add immersive or spatial features (spatial anchors, 3D content), add the Meta Spatial SDK. Multiple panels don't need it: anchor and place windows with the Meta VR Layout SDK (`hz-metavrx-layout-sdk`), or launch activities with `FLAG_ACTIVITY_LAUNCH_ADJACENT`, `FLAG_ACTIVITY_NEW_TASK`, and `FLAG_ACTIVITY_MULTIPLE_TASK` (see [panel-layout.md](panel-layout.md)). Meta Spatial SDK is published to [Maven Central](https://central.sonatype.com/artifact/com.meta.spatial/meta-spatial-sdk) — no custom repository entry is needed. Make the following **additions** to your existing Gradle files; do not replace the files wholesale.

Adding Meta Spatial SDK makes the app no longer 2D-only, so set `targetSdk = 34`.

Don't copy versions from this file. Read the current Spatial SDK version from [Maven Central](https://central.sonatype.com/artifact/com.meta.spatial/meta-spatial-sdk) or the `hz-spatial-sdk` skill, and use the KSP release that supports your Kotlin version.

**`build.gradle.kts` (project-level)** — add to the existing `plugins { }` block:

```kotlin
id("com.meta.spatial.plugin") version "<spatial-sdk-version>" apply true
id("com.google.devtools.ksp") version "<ksp-version>" apply true
```

**`app/build.gradle.kts`** — add to the existing `plugins { }` block:

```kotlin
id("com.meta.spatial.plugin")
id("com.google.devtools.ksp")
```

**`app/build.gradle.kts`** — add to the existing `dependencies { }` block:

```kotlin
val metaSpatialSdkVersion = "<spatial-sdk-version>"

implementation("com.meta.spatial:meta-spatial-sdk:$metaSpatialSdkVersion")
implementation("com.meta.spatial:meta-spatial-sdk-toolkit:$metaSpatialSdkVersion")
implementation("com.meta.spatial:meta-spatial-sdk-vr:$metaSpatialSdkVersion")
ksp("com.meta.spatial.plugin:com.meta.spatial.plugin.gradle.plugin:$metaSpatialSdkVersion")
```

See the `hz-spatial-sdk` skill for full Spatial SDK usage (ECS architecture, panels, 3D objects).

### Optional: Meta Platform SDK

For social features, achievements, in-app purchases, or user identity, add the Platform SDK from Maven Central (`mavenCentral()`): `core-kotlin` plus one artifact per feature, copying each coordinate from the feature's reference file in the `hz-platform-sdk` skill:

```kotlin
dependencies {
    implementation("com.meta.horizon.platform.sdk:core-kotlin:<version>")
}
```

## Build Variants

If you are maintaining both a standard Android build and a Meta VR build, use product flavors:

```kotlin
// app/build.gradle.kts
android {
    flavorDimensions += "platform"

    productFlavors {
        create("phone") {
            dimension = "platform"
            // Unchanged phone and tablet settings
        }
        create("quest") {
            dimension = "platform"
            // Horizon OS-specific settings
        }
    }
}
```

Then use source sets for platform-specific code:

```
app/
  src/
    main/          # Shared code
    phone/         # Phone-only code and resources
      AndroidManifest.xml   # Phone-specific manifest entries
    quest/         # Horizon OS-only code and resources
      AndroidManifest.xml   # Horizon OS-specific manifest entries (supportedDevices, etc.)
```

### Already have flavors?

| Approach | Effect | Fits when |
|---|---|---|
| Add a second dimension (`flavorDimensions += "platform"`) | Variants double and every task and output path is renamed (`assembleProdRelease` becomes `assembleProdQuestRelease`); update CI and scripts | Horizon OS differences touch dependencies, manifest entries, or many files |
| Add `quest` to an existing dimension | No existing task is renamed, but `quest` can't combine with the other flavors in that dimension | The existing dimension is already about distribution (for example, store builds) |
| No flavor: detect at runtime with `HorizonOsDetector.isOnHorizonOs(context)` | One APK; panel-only code and its dependencies also ship to phones | The differences are a few layout or UI branches |

### Flavor bridge for Horizon OS-only libraries

To keep a Horizon OS-only library such as the Meta VR Layout SDK out of the phone build, define one function in each flavor's source set (never in `main`) and call it from shared code:

```kotlin
// src/phone/java/com/example/app/PlatformScene.kt
import androidx.compose.runtime.Composable

@Composable
fun PlatformScene(content: @Composable () -> Unit) = content()
```

```kotlin
// src/quest/java/com/example/app/PlatformScene.kt
import androidx.compose.runtime.Composable
import metavrx.layout.compose.SpatialScene

@Composable
fun PlatformScene(content: @Composable () -> Unit) = SpatialScene { content() }
```

```kotlin
// app/build.gradle.kts
dependencies {
    "questImplementation"(platform("com.meta.metavrx:metavrx-bom:<bom-version>"))
    "questImplementation"("com.meta.metavrx.layout:layout-compose-compat")
    "questImplementation"("com.meta.metavrx.layout:layout-window-compose-compat")
}
```

`main` calls `PlatformScene { App() }`.

## ProGuard / R8 Configuration

Standard R8 shrinking works on Horizon OS. If using Meta SDKs, add their ProGuard rules:

```kotlin
// app/build.gradle.kts
android {
    buildTypes {
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
}
```

```proguard
# proguard-rules.pro

# Keep Meta SDK classes if using Platform SDK
-keep class com.oculus.** { *; }
-keep class com.meta.** { *; }

# Standard Android keep rules
-keepattributes *Annotation*
-keepattributes SourceFile,LineNumberTable
```

## Signing Configuration

For Horizon Store submission, use a release keystore (never the debug keystore):

```kotlin
// app/build.gradle.kts
android {
    signingConfigs {
        create("release") {
            storeFile = file("keystore/release.keystore")
            storePassword = System.getenv("KEYSTORE_PASSWORD")
            keyAlias = System.getenv("KEY_ALIAS")
            keyPassword = System.getenv("KEY_PASSWORD")
            // Horizon Store requires APK Signature Scheme v2 (v1-only APKs are rejected).
            // v2 signing is enabled by default in AGP 7.0+. If you are using an older
            // version of AGP, add: v2SigningEnabled = true
        }
    }

    buildTypes {
        release {
            signingConfig = signingConfigs.getByName("release")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
}
```

Keep your keystore secure and backed up. Losing the keystore means you cannot update your app on the Horizon Store.

## Building and Installing

Build the release APK and install on a connected Meta VR device:

```bash
# Build the release APK
./gradlew assembleRelease

# Or for the quest flavor specifically
./gradlew assembleQuestRelease

# Install on a connected device
adb install -r app/build/outputs/apk/quest/release/app-quest-release.apk

# Launch the app
adb shell am start -n com.example.myquestapp/.MainActivity
```

The optional `metavr` CLI can also install and launch the APK.

## Common Build Issues

| Issue | Cause | Fix |
|---|---|---|
| Upload error: `The Android min SDK version is 35, but should be 34 or lower` | `minSdk` above 34 | Set `minSdk` to 29-34 |
| Missing `supportedDevices` | Meta VR device targeting is incomplete | Add `com.oculus.supportedDevices` meta-data |
| Google Play Services dependency | GMS not available on Meta VR devices | Remove or make optional with `compileOnly` |
| `INSTALL_FAILED_NO_MATCHING_ABIS` | APK missing ARM64 native libs | Ensure `ndk.abiFilters` includes `arm64-v8a` |
| Large APK size | Unoptimized resources | Enable `shrinkResources`, use WebP images, strip unused ABIs |

For native libraries, ensure you build for ARM64:

```kotlin
android {
    defaultConfig {
        ndk {
            abiFilters += listOf("arm64-v8a") // Meta VR devices use ARM64
        }
    }
}
```
