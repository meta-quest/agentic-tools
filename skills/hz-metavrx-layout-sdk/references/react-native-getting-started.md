# Onboarding to the Layout SDK with React Native

How to wire a React Native app to consume the SDK. This is the build-system
half — for the API itself see [react-native-api-reference.md](react-native-api-reference.md).

The React Native SDK is a thin JS/Flow layer over a native bridge. Spatial behavior
requires Meta VR v207+; on flat Android, iOS, and web each window uses its configured
fallback (inline by default, or unmounted with `fallback="drop"`), so the same JSX
ships on every platform with no `Platform.OS` branching at call sites.

## Install the package

The scene package is `@metavr/layout-compat`; window components, hooks, anchor/offset
types and constants come from `@metavr/layout-window-compat`. Install both as direct
app dependencies, using matching versions:

```bash
yarn add @metavr/layout-compat @metavr/layout-window-compat
```

Their Android autolinking projects resolve the matching Maven artifacts
`com.meta.metavrx.layout:layout-react-compat` and
`com.meta.metavrx.layout:layout-window-react-compat`. Make those artifacts available
to Gradle and keep JS/native major.minor versions aligned.

Peer dependencies you provide: `react >=18.2.0`, `react-native >=0.85.0`.

```js
import {SpatialSceneProvider} from '@metavr/layout-compat';
import {SpatialWindow, createWindowScene} from '@metavr/layout-window-compat';
```

## Wire the provider

Wrap your app root **once** in `<SpatialSceneProvider>` and pass the window
scene from `createWindowScene()` as its `initializer`. The provider manages
the native scene lifecycle. Render `<SpatialWindow>`s beneath it.

```jsx
const windowScene = createWindowScene();

<SpatialSceneProvider initializer={windowScene}>
  <App />
</SpatialSceneProvider>
```

Branch on availability with `useSpatialScene()` when you need to
(`{isSpatialAvailable}` is `false` on iOS / web / flat Android, or when native
init fails). See [react-native-api-reference.md](react-native-api-reference.md).
