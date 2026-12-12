# Spatial UI

This reference covers the current IWSDK spatial UI workflow. The recommended
path today is:

1. author `.uikitml` source files under `public/ui/`
2. let Vite copy those source files unchanged into the build
3. load them at runtime with `AssetType.UIKitML` / `UIKitMLAsset`, or the
   supported `PanelUI` compatibility path below
4. wire behavior using the loaded `UIKitDocument`

`@iwsdk/core` re-exports `UIKit` from `@pmndrs/uikit` for programmatic work.
The current manifest-backed starter uses UIKitML assets; existing `PanelUI`
projects also load the source directly, not compiled JSON.

## Source And Feature Setup

Enable `features.spatialUI` in the options passed to `World.create(...)` (or
`world.features.spatialUI` in `iwsdk.config.json`):

```typescript
import { AssetType, World } from '@iwsdk/core';

const welcomeUiUrl = `${import.meta.env.BASE_URL}ui/welcome.uikitml`;
const world = await World.create(container, {
  assets: {
    welcome: { url: welcomeUiUrl, type: AssetType.UIKitML },
  },
  features: { spatialUI: { kit: 'horizon', preferredColorScheme: 'system' } },
});
```

Vite serves `public/ui/welcome.uikitml` unchanged; no UIKitML compilation
plugin is needed. Append `ui/welcome.uikitml` without a leading slash to
`import.meta.env.BASE_URL`. This gives `/ui/welcome.uikitml` at the site root
and, for example, `/demo/ui/welcome.uikitml` at a `/demo/` base. Reuse the
same `welcomeUiUrl` in `PanelUI.config` and every query filtering that field.

## Example `welcome.uikitml`

```xml
<style>
  .panel-container {
    align-items: flex-start;
    padding-top: 8px;
    padding-right: 8px;
    padding-bottom: 8px;
    padding-left: 8px;
    width: 344px;
    display: flex;
    flex-direction: column;
    background-color: #09090b;
    border-color: #27272a;
    border-width: 1px;
    border-radius: 16px;
  }

  #xr-button {
    width: 100%;
    padding-top: 8px;
    padding-right: 8px;
    padding-bottom: 8px;
    padding-left: 8px;
    margin-top: 12px;
    background-color: #fafafa;
    color: #09090b;
    border-radius: 8px;
    font-size: 18px;
    cursor: pointer;
  }
</style>
<Panel class="panel-container">
  <h1>Hello, Immersive Web!</h1>
  <button id="xr-button">Enter XR</button>
</Panel>
```

## Mounting A Manifest-Backed Panel

After `World.create(...)` resolves, instantiate the registered UIKitML asset:

```typescript
import { PokeInteractable, RayInteractable, UIKitMLAsset } from '@iwsdk/core';

const panel = await world.assets.instantiate<UIKitMLAsset>('welcome');
const panelEntity = world.createTransformEntity(panel)
  .addComponent(RayInteractable)
  .addComponent(PokeInteractable);
panelEntity.object3D!.position.set(0, 1.5, -1.4);
panelEntity.object3D!.scale.setScalar(0.4);
const xrButton = panel.getElementById('xr-button');
const launchXR = () => world.launchXR();
xrButton?.addEventListener('click', launchXR);
```

When the panel is torn down, remove the same listener with
`xrButton?.removeEventListener('click', launchXR)`.

Native scene files can instead reference the same `welcome` asset ID. For
an existing application using the compatibility components, use the raw-source
`PanelUI` path below.

## Mounting A Compatibility `PanelUI` Panel

```typescript
import {
  PanelUI,
  PokeInteractable,
  RayInteractable,
  ScreenSpace,
} from '@iwsdk/core';

const panelEntity = world
  .createTransformEntity()
  .addComponent(PanelUI, {
    config: welcomeUiUrl,
  })
  .addComponent(RayInteractable)
  .addComponent(PokeInteractable)
  .addComponent(ScreenSpace, {
    top: '20px',
    left: '20px',
    height: '50%',
  });

panelEntity.object3D!.position.set(0, 1.5, -1.4);
panelEntity.object3D!.scale.setScalar(0.4);
```

This supported compatibility pattern uses a transform-backed panel with
pointer tags. `ScreenSpace` is an optional browser-only overlay: it moves the
document under the camera outside XR, then restores the authored world
placement when XR starts.

## `PanelDocument` And `UIKitDocument`

When `PanelUISystem` finishes loading a panel, IWSDK adds a `PanelDocument`
component containing a `UIKitDocument`. That `UIKitDocument` is the main bridge
for runtime behavior.

```typescript
import {
  PanelDocument,
  PanelUI,
  UIKitDocument,
  VisibilityState,
  createSystem,
  eq,
} from '@iwsdk/core';

const welcomeUiUrl = `${import.meta.env.BASE_URL}ui/welcome.uikitml`;

export class PanelSystem extends createSystem({
  welcomePanel: {
    required: [PanelUI, PanelDocument],
    where: [eq(PanelUI, 'config', welcomeUiUrl)],
  },
}) {
  init() {
    this.queries.welcomePanel.subscribe('qualify', (entity) => {
      const document = PanelDocument.data.document[
        entity.index
      ] as UIKitDocument;
      const xrButton = document.getElementById('xr-button');
      if (!xrButton) return;

      xrButton.addEventListener('click', () => {
        if (this.world.visibilityState.value === VisibilityState.NonImmersive) {
          this.world.launchXR();
        } else {
          this.world.exitXR();
        }
      });
    });
  }
}
```

Useful current `UIKitDocument` helpers:

- `getElementById(...)`
- `getElementsByClassName(...)`
- `querySelector(...)`
- `querySelectorAll(...)`

## Screen-Space Vs World-Space UI

- Use `ScreenSpace` for browser-only menus, inspectors, and developer tooling.
- Use authored world-space panels for immersive diegetic UI and interactions.
- Keep panel count modest because each panel adds rendering cost.

`ScreenSpace` is not an immersive viewer-pinned HUD. For an exceptional small,
non-interactive indicator that needs exact view alignment, explicitly parent
its transform entity. This example uses a registered `transient-indicator`
UIKitML asset:

```typescript
import { UIKitMLAsset } from '@iwsdk/core';

const indicator = world.createTransformEntity(
  await world.assets.instantiate<UIKitMLAsset>('transient-indicator'),
  world.playerHeadEntity,
);
indicator.object3D!.position.set(0, 0, -1.4);
```

The feature that shows the indicator must hide or remove it when the indication
ends. Do not attach menus, reading surfaces, or persistent status panels to the
head; use world-space placement and validate comfort on-device.

## Best Practices

- **Use the source-backed runtime route.** New starter scenes reference
  `AssetType.UIKitML` assets; `PanelUI` remains supported for existing code.
- **Keep UIKitML as source.** Vite copies `public/ui/*.uikitml` unchanged;
  the runtime parses it. Do not point `PanelUI.config` at compiled JSON.
- **Size world-space UI through its transform.** `PanelUI` only has `config`;
  scale the entity's `object3D` rather than adding `maxWidth` or `maxHeight`.
- **Pair panels with pointer interactables.** `RayInteractable` and
  `PokeInteractable` are what make panel entities feel clickable on-device.
- **Validate text size and contrast on-device.** Spatial UI that looks fine on a
  laptop often ships too small or too low-contrast for Meta VR optics.
- **Prefer one coherent panel over many small floating widgets.** That is
  easier to scan, cheaper to render, and simpler to debug.
