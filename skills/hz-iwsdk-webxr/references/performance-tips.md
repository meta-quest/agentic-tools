# Performance Tips

This reference covers performance optimization techniques for WebXR applications built with IWSDK running on Meta VR hardware.

## Frame Rate Targets

Meta VR devices require consistent frame delivery to maintain presence and comfort:

| Device        | Supported Refresh Rates     | Frame Budget    |
| ------------- | --------------------------- | --------------- |
| Quest 2       | 72Hz, 80Hz, 90Hz, 120Hz    | 13.9ms at 72Hz  |
| Quest 3       | 72Hz, 80Hz, 90Hz, 120Hz    | 13.9ms at 72Hz  |
| Quest 3S      | 72Hz, 80Hz, 90Hz            | 13.9ms at 72Hz  |
| Quest Pro     | 72Hz, 80Hz, 90Hz            | 13.9ms at 72Hz  |

The frame budget is the total time available for both CPU and GPU work. At 72Hz, you have 13.9ms per frame. At 90Hz, only 11.1ms. Exceeding the budget causes frame drops, judder, and motion sickness.

## Fixed Foveated Rendering (FFR)

FFR reduces the resolution at the edges of each eye's view, where the user is less likely to look. This significantly reduces fragment shader workload.

IWSDK 1.2.0's renderer defaults to `1.0` (maximum foveation) and applies
it when the XR session starts. Leave the default for maximum foveation. If
peripheral text needs more detail, try a lower value before or during XR and
measure the performance cost on-device:

```typescript
// Less foveation than the default; 0 turns foveation off.
world.renderer.xr.setFoveation(0.5);
```

The renderer applies the value to the active projection or base layer's
`fixedFoveation`. The browser maps values to available levels; they are not
fixed resolution percentages.

## Application SpaceWarp

WebXR Space Warp is an experimental addition to WebXR Layers. It uses
app-provided motion vectors and depth to synthesize frames at a reduced
application frame rate. It is not an IWSDK feature switch.

On Meta Quest, the public guide requires Browser 24.2 or later. Before testing
this experimental feature, enable **WebXR Space Warp** in `chrome://flags` and
relaunch the browser. That opt-in does not replace the renderer integration.

A custom renderer integration must:

- Request the `layers` and `space-warp` session features.
- Create an `XRProjectionLayer` with `textureType: 'texture-array'`.
- Enable `EXT_color_buffer_half_float` for the motion-vector texture.
- Render motion vectors and depth into the `XRWebGLSubImage` textures each
  frame, using their own viewport dimensions and the previous frame's matrices.
- Update the projection layer's delta pose when the player moves in the world.

The released IWSDK structured XR options do not provide this integration.
Do not add `navigator.xr.enableSpaceWarp(...)` or assume that requesting layers
alone supplies motion vectors. For a custom implementation, follow the
[WebXR Space Warp guide and draft sample](https://developers.meta.com/horizon/documentation/web/webxr-space-warp/).
Keep the normal IWSDK rendering path until that integration is implemented
and validated on-device.

Caveats:

- Space Warp does not work with translucent scene objects. Separate WebXR
  composition layers may handle transparency where the use case allows.
- SpaceWarp adds latency and can produce artifacts on fast-moving objects
- It works best for applications with relatively static scenes
- UI text may shimmer -- consider using compositor layers for important UI
- Not all content types benefit equally from SpaceWarp

## Draw Call Optimization

Draw calls are one of the biggest performance bottlenecks on Meta VR devices. Each unique material/geometry combination is a separate draw call.

### Batching Geometries

Combine multiple meshes that share the same material:

```typescript
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

const geometries = [];
for (let i = 0; i < 100; i++) {
  const geo = new THREE.BoxGeometry(0.1, 0.1, 0.1);
  geo.translate(Math.random() * 10, 0, Math.random() * 10);
  geometries.push(geo);
}

const mergedGeometry = mergeGeometries(geometries);
const material = new THREE.MeshStandardMaterial({ color: 0x888888 });
const batchedMesh = new THREE.Mesh(mergedGeometry, material);
```

### Instanced Rendering

For many identical objects, use `THREE.InstancedMesh`:

```typescript
const geometry = new THREE.BoxGeometry(0.2, 0.2, 0.2);
const material = new THREE.MeshStandardMaterial({ color: 0x44aa88 });
const instanceCount = 1000;
const instancedMesh = new THREE.InstancedMesh(geometry, material, instanceCount);

const matrix = new THREE.Matrix4();
for (let i = 0; i < instanceCount; i++) {
  matrix.setPosition(
    Math.random() * 20 - 10,
    Math.random() * 5,
    Math.random() * 20 - 10
  );
  instancedMesh.setMatrixAt(i, matrix);
}
instancedMesh.instanceMatrix.needsUpdate = true;
```

This renders 1000 cubes in a single draw call.

### Draw Call Budget

Aim for fewer than 100 draw calls total on Meta VR devices. Monitor draw calls with:

```typescript
console.log('Draw calls:', world.renderer.info.render.calls);
console.log('Triangles:', world.renderer.info.render.triangles);
```

## Texture Optimization

- **Compress textures**: Use KTX2 with Basis Universal compression. Three.js supports this via `KTX2Loader`.
- **Use mipmaps**: Always enable mipmaps for textures viewed at varying distances. Three.js generates them by default for power-of-two textures.
- **Limit resolution**: Meta VR GPUs have limited memory bandwidth. Avoid textures larger than 2048x2048. Use 1024x1024 or smaller where possible.
- **Atlas textures**: Combine multiple small textures into a single texture atlas to reduce material count and draw calls.

```typescript
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';

const ktx2Loader = new KTX2Loader()
  .setTranscoderPath('/basis/')
  .detectSupport(renderer);

const texture = await ktx2Loader.loadAsync('/textures/environment.ktx2');
```

## Asset Loading

Use `AssetManifest` plus `World.create(...)` for startup preloading, then query
assets from `AssetManager` by key:

```typescript
import { AssetManager, AssetType, World } from '@iwsdk/core';

const world = await World.create(container, {
  assets: {
    lobby: {
      url: '/models/lobby.gltf',
      type: AssetType.GLTF,
      priority: 'critical',
    },
  },
});

const lobby = AssetManager.getGLTF('lobby')?.scene.clone();
if (lobby) {
  world.createTransformEntity(lobby);
}
```

Best practices:

- Load assets asynchronously during a loading screen
- Show a loading UI with progress indication
- Preload critical assets before entering VR
- Use compressed formats (glTF binary `.glb` with Draco/meshopt compression, KTX2 textures)

## Profiling Tools

### Chrome DevTools

Connect to the Quest Browser via `chrome://inspect` on your desktop Chrome:

1. Connect the device via USB
2. Open `chrome://inspect` in desktop Chrome
3. Find the Quest Browser tab running your app
4. Click "inspect" to open DevTools
5. Use the Performance tab to record and analyze CPU traces

### OVR Metrics Tool

An on-device overlay that displays real-time performance metrics:

- FPS (actual vs target)
- CPU and GPU frame times
- CPU and GPU utilization levels
- Thermal state

Install it from the Meta Quest Developer Hub or via ADB:

```bash
metavr adb logcat --tag OVRMetrics
```

### Three.js Renderer Info

Log renderer statistics each frame:

```typescript
import { createSystem } from '@iwsdk/core';

export class DebugStatsSystem extends createSystem({}) {
  private frames = 0;

  update() {
    if (++this.frames % 300 === 0) {
      const info = this.renderer.info;
      console.log(`Draw calls: ${info.render.calls}`);
      console.log(`Triangles: ${info.render.triangles}`);
      console.log(`Textures: ${info.memory.textures}`);
      console.log(`Geometries: ${info.memory.geometries}`);
    }
  }
}

world.registerSystem(DebugStatsSystem);
```

## Media Layers

Use IWSDK's `XRQuadLayer` for content rendered into a composition layer. Create
the world with `xr.features.layers: true` so IWSDK registers `XRLayerSystem`.
The system retains the projection layer, manages content-layer lifetimes, and
provides a textured-plane fallback outside supported XR sessions.

```typescript
import {
  Mesh, MeshBasicMaterial, OrthographicCamera, PlaneGeometry, Scene,
  SRGBColorSpace, VideoTexture, World, XRQuadLayer,
} from '@iwsdk/core';

// Call from a user action so playback is permitted.
async function addVideoLayer(world: World): Promise<() => void> {
  const video = document.createElement('video');
  video.src = '/videos/intro.mp4';
  video.playsInline = true;
  await video.play();

  const texture = new VideoTexture(video);
  texture.colorSpace = SRGBColorSpace;
  const geometry = new PlaneGeometry(2, 1.125);
  const material = new MeshBasicMaterial({ map: texture });
  const videoScene = new Scene();
  videoScene.add(new Mesh(geometry, material));
  const videoCamera = new OrthographicCamera(-1, 1, 0.5625, -0.5625, 0.1, 10);
  videoCamera.position.z = 1;

  const entity = world.createTransformEntity().addComponent(XRQuadLayer, {
    width: 2,
    height: 1.125,
    pixelWidth: 1024,
    pixelHeight: 576,
    renderCallback: () => world.renderer.render(videoScene, videoCamera),
  });
  entity.object3D!.position.set(0, 1.5, -3);

  return () => {
    entity.removeComponent(XRQuadLayer);
    entity.destroy();
    video.pause();
    texture.dispose();
    geometry.dispose();
    material.dispose();
    video.removeAttribute('src');
    video.load();
  };
}
```

This example renders a `VideoTexture` into the owned quad layer; it is not a
direct `XRMediaBinding` video layer. Do not replace the IWSDK session's `layers`
array or insert `session.renderState.baseLayer`: the supported-layers path
uses an `XRProjectionLayer` instead. Validate actual compositor support,
playback, and performance on-device.

## Three.js Tips

### Dispose Unused Resources

Three.js does not automatically garbage-collect GPU resources. Dispose them explicitly:

```typescript
import type { BufferGeometry, Entity, Material, Object3D } from '@iwsdk/core';

type Drawable = Object3D & {
  geometry?: BufferGeometry;
  material?: Material | Material[];
};

// Only for resources exclusively owned by this entity, not shared pool assets.
function removeOwnedEntity(entity: Entity) {
  entity.object3D?.traverse((child) => {
    const drawable = child as Drawable;
    drawable.geometry?.dispose();
    if (drawable.material) {
      const materials = Array.isArray(drawable.material)
        ? drawable.material : [drawable.material];
      materials.forEach((material) => material.dispose());
    }
  });
  entity.destroy();
}
```

Dispose owned textures separately after their last user is removed. Do not
free geometry, materials, or textures while pooled/shared entities still use them.

### Object Pooling

Reuse objects instead of creating and destroying them:

```typescript
import {
  Entity, Mesh, SphereGeometry, MeshBasicMaterial, World,
  createComponent,
} from '@iwsdk/core';
import { Velocity } from './components/velocity';

export const Pooled = createComponent('Pooled', {});
const bulletGeometry = new SphereGeometry(0.02);
const bulletMaterial = new MeshBasicMaterial({ color: 0xffcc00 });

class BulletPool {
  private pool: Entity[] = [];

  acquire(world: World): Entity {
    const entity = this.pool.pop() ?? this.createBullet(world);
    entity.removeComponent(Pooled);
    entity.object3D!.visible = true;
    return entity;
  }

  release(entity: Entity): void {
    if (entity.hasComponent(Pooled)) return;
    entity.addComponent(Pooled);
    entity.object3D!.visible = false;
    entity.setValue(Velocity, 'x', 0);
    entity.setValue(Velocity, 'y', 0);
    entity.setValue(Velocity, 'z', 0);
    this.pool.push(entity);
  }

  private createBullet(world: World): Entity {
    return world.createTransformEntity(new Mesh(bulletGeometry, bulletMaterial), {
      persistent: true,
    }).addComponent(Velocity, { x: 0, y: 0, z: 0 });
  }
}
```

Use the scalar `Velocity` component from `SKILL.md`. Every movement, collision,
or lifetime query that processes bullets must include `excluded: [Pooled]`;
visibility alone does not stop ECS updates. Register `Pooled` before acquiring
bullets. This pool spans level changes, so its entities are persistent. The
owning feature must release active bullets on level changes and destroy all
pool entities before disposing their shared geometry and material at shutdown.

### Avoid Allocations in the Render Loop

Pre-allocate temporary vectors and quaternions:

```typescript
import { Vector3, createSystem } from '@iwsdk/core';
import { Velocity } from './components/velocity';
import { Pooled } from './bullet-pool';

export class MovementSystem extends createSystem({
  moving: { required: [Velocity], excluded: [Pooled] },
}) {
  private direction = new Vector3();

  update(delta: number) {
    for (const entity of this.queries.moving.entities) {
      this.direction.set(
        Velocity.data.x[entity.index],
        Velocity.data.y[entity.index],
        Velocity.data.z[entity.index],
      );
      entity.object3D?.position.addScaledVector(this.direction, delta);
    }
  }
}
```

## Multiview Rendering

Multiview draws both eyes in a shared pass when the renderer and runtime
support it. IWSDK 1.2.0 constructs its renderer with `multiviewStereo: true`.
The renderer still checks `OCULUS_multiview` and projection-layer support;
assigning a new `renderer.xr.useMultiview` property does not configure it.

Inspect the actual runtime state after entering XR:

```typescript
const xr = world.renderer.xr;
if (xr.isPresenting && 'isMultiview' in xr) {
  console.log('Multiview active:', xr.isMultiview === true);
}
```

The guard also works with upstream Three.js typings that do not declare the
super-three runtime flag. For a custom renderer, use the selected release's
constructor and texture-array projection integration. Do not infer active
multiview from extension availability alone or promise an exact reduction in
the entire application's draw-call count.

## Performance Checklist

Use this checklist when optimizing a WebXR application for Meta VR:

- [ ] Draw calls under 100
- [ ] Triangle count under 750K per eye
- [ ] Textures compressed (KTX2/Basis)
- [ ] No textures larger than 2048x2048
- [ ] Numeric FFR value tuned and checked for visual quality
- [ ] Active multiview state checked after entering XR
- [ ] No per-frame allocations in `update(...)`
- [ ] Unused geometries and materials disposed
- [ ] Object pooling for frequently created/destroyed entities
- [ ] Asset loading with progress UI
- [ ] Video playback using compositor layers
- [ ] Tested on-device at target refresh rate
- [ ] No thermal throttling warnings in logs
