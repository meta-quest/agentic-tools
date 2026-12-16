# Onboarding to the Layout SDK with Gradle

How to wire an Android app's **Gradle build** to consume the SDK. This is the
build-system half — for the API itself see the other reference files in this skill.

- [Start from a sample](#start-from-a-sample)
- [Integrate into an existing app](#integrate-into-an-existing-app)
- [Build & install](#build--install)

The SDK is on Maven Central. Import it through the MetaVRX BOM
(`com.meta.metavrx:metavrx-bom`), which keeps the Meta VR SDKs for Android on
compatible versions, and leave the version off each Layout artifact.

> **Version:** don't copy a BOM version from memory or from this file. Read the
> current one from the Meta VR Layout SDK page
> (`metavr docs fetch https://developers.meta.com/vr/documentation/android-apps/meta-vr-layout-sdk/`)
> or from Maven Central (`com.meta.metavrx:metavrx-bom`). `<bom-version>` below
> stands in for it.

## Start from a sample

The CookVrx sample is a complete Gradle project:
[github.com/meta-quest/horizon-android-samples, `metavrx/layout/compose/CookVrx`](https://github.com/meta-quest/horizon-android-samples/tree/main/metavrx/layout/compose/CookVrx).

## Integrate into an existing app

1. Make sure `mavenCentral()` is in your repositories (`settings.gradle.kts`):

   ```kotlin
   dependencyResolutionManagement {
     repositories {
       google()
       mavenCentral()
     }
   }
   ```

2. Add the BOM and the two Compose artifacts to `gradle/libs.versions.toml`:

   ```toml
   [versions]
   metavrx-bom = "<bom-version>"

   [libraries]
   metavrx-bom = { module = "com.meta.metavrx:metavrx-bom", version.ref = "metavrx-bom" }
   metavrx-layout-compose = { module = "com.meta.metavrx.layout:layout-compose-compat" }
   metavrx-layout-window-compose = { module = "com.meta.metavrx.layout:layout-window-compose-compat" }
   ```

3. Declare them in the app module's `build.gradle.kts`:

   ```kotlin
   dependencies {
     implementation(platform(libs.metavrx.bom))
     implementation(libs.metavrx.layout.compose)        // SpatialScene
     implementation(libs.metavrx.layout.window.compose) // SpatialWindow, WindowModifier
   }
   ```

   Without a version catalog, the same thing is
   `implementation(platform("com.meta.metavrx:metavrx-bom:<bom-version>"))` plus
   `implementation("com.meta.metavrx.layout:layout-compose-compat")` and
   `implementation("com.meta.metavrx.layout:layout-window-compose-compat")`.

   **You do not need to re-declare the SDK's runtime dependencies.** The SDK's POM
   declares them (AndroidX Activity, Compose runtime + ui, Lifecycle, SavedState,
   kotlinx-coroutines), so Gradle pulls them in transitively. Declare only what
   *your own* code references directly — e.g.
   `androidx.compose.foundation:foundation` for layout/`BasicText` and the Compose BOM
   to align versions.

4. Enable Compose in the app module (if not already):

   ```kotlin
   android {
     namespace = "com.example.app"
     buildFeatures { compose = true }
   }
   ```

   Apply the Kotlin Compose compiler plugin and use a Compose BOM. The SDK targets
   Kotlin/JVM 17.

5. **Manifest** — you don't need to hand-add the volumetric-window permission or
   the Horizon OS SDK declarations: the AARs ship manifest entries that AGP merges
   into your app. Spatial windows need Horizon OS **v207+** at runtime; below that,
   and on phones, the SDK uses its non-spatial fallback (see
   [compose-placement-and-fallback.md](compose-placement-and-fallback.md)). Set your
   app's package via `namespace` in `build.gradle.kts` — no `package` attribute in
   the manifest is required.

6. Sync Gradle and add the imports. `SpatialScene` is in `metavrx.layout.compose`.
   `SpatialWindow` is in `metavrx.layout.window.compose`; `WindowModifier` and its
   types are in `metavrx.layout.window.compose.layout`; lifecycle and fallback types
   are in `metavrx.layout.window.compose.state`.

   `size`, `anchor`, `offset`, `width`, `height` and `background` are top-level
   extension functions on `WindowModifier`, not members. Import each one you call,
   or `WindowModifier.size(…)` doesn't resolve:

   ```kotlin
   import androidx.compose.ui.unit.dp
   import metavrx.layout.compose.SpatialScene
   import metavrx.layout.window.compose.LocalFallbackStrategy
   import metavrx.layout.window.compose.LocalPromoted
   import metavrx.layout.window.compose.LocalSpatialWindowSupport
   import metavrx.layout.window.compose.SpatialWindow
   import metavrx.layout.window.compose.layout.OffsetStep
   import metavrx.layout.window.compose.layout.WindowAnchor
   import metavrx.layout.window.compose.layout.WindowDefaults
   import metavrx.layout.window.compose.layout.WindowEdge
   import metavrx.layout.window.compose.layout.WindowModifier
   import metavrx.layout.window.compose.layout.WindowOffset
   import metavrx.layout.window.compose.layout.WindowSize
   import metavrx.layout.window.compose.layout.anchor      // extension
   import metavrx.layout.window.compose.layout.background  // extension
   import metavrx.layout.window.compose.layout.height      // extension
   import metavrx.layout.window.compose.layout.offset      // extension
   import metavrx.layout.window.compose.layout.size        // extension
   import metavrx.layout.window.compose.layout.width       // extension
   import metavrx.layout.window.compose.state.WindowFallback
   import metavrx.layout.window.compose.state.WindowLifecycle
   import metavrx.layout.window.compose.state.rememberWindowState
   ```

   Keep only the ones your file uses.

## Build & install

```bash
./gradlew assembleDebug      # build the APK
./gradlew installDebug       # install to a connected device/emulator
```
