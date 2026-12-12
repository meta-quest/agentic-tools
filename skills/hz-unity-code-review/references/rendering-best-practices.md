# Rendering Best Practices for Unity on Meta VR

This document covers Meta VR-specific rendering configuration, pipeline settings, and shader guidelines for optimal VR performance.

## Single-Pass Multiview

**This MUST be enabled. It is the single most impactful rendering optimization for VR.**

Single-pass multiview (also called single-pass instanced) renders both eyes in a single render pass using GPU instancing. Without it, the entire scene is rendered twice — doubling CPU draw call overhead.

### How to Enable

1. Go to **Player Settings > XR Plug-in Management > Oculus**
2. Set **Stereo Rendering Mode** to **Multiview**

### Code Considerations

Custom shaders must support single-pass multiview. The example below is **URP only**: it uses the URP shader library. For Built-in shaders, check stereo instancing support using that pipeline’s shader includes; do not copy the URP include into a Built-in project.

```hlsl
// In custom shaders, include the multiview macros:
#include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

// Use UNITY_VERTEX_INPUT_INSTANCE_ID and UNITY_VERTEX_OUTPUT_STEREO
struct Attributes
{
    float4 positionOS : POSITION;
    UNITY_VERTEX_INPUT_INSTANCE_ID
};

struct Varyings
{
    float4 positionCS : SV_POSITION;
    UNITY_VERTEX_OUTPUT_STEREO
};

Varyings vert(Attributes input)
{
    Varyings output;
    UNITY_SETUP_INSTANCE_ID(input);
    UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(output);
    output.positionCS = TransformObjectToHClip(input.positionOS.xyz);
    return output;
}
```

Shaders that do not include these macros will fall back to multi-pass rendering, defeating the optimization.

## Fixed Foveated Rendering (FFR)

FFR reduces the fragment shading resolution at the edges of each eye's view, where the lens optics already reduce perceived detail. This provides significant GPU savings with minimal visual impact.

### FFR Levels

| Level | Center | Edge Reduction | Use Case |
|-------|--------|---------------|----------|
| Off | Full | None | Text-heavy menus or other scenes with GPU headroom |
| Low | Full | Slight | Minimal quality impact |
| Medium | Full | Moderate | Starting point for profiling |
| High | Full | Aggressive | GPU-bound scenes where edge quality remains acceptable |
| HighTop | Full | Same as High | On Quest, `OVRManager.foveatedRenderingLevel` maps HighTop to High through both the Unity OpenXR and OVRPlugin paths |

Check GPU frame time and peripheral image quality on the device. If you vary the level, change it at scene or menu transitions rather than frequently within the same scene.

### How to Enable

```csharp
using UnityEngine;
using UnityEngine.XR;

public class FFRController : MonoBehaviour
{
    void Start()
    {
        // Set FFR level via OVRManager
        OVRManager.foveatedRenderingLevel = OVRManager.FoveatedRenderingLevel.High;

        // Enable dynamic FFR to auto-adjust based on GPU load
        OVRManager.useDynamicFoveatedRendering = true;
    }
}
```

### Dynamic FFR

When `useDynamicFoveatedRendering` is enabled, the system adjusts the level with GPU utilization, up to the configured level. Choose that maximum by profiling the scene.

## Application SpaceWarp (AppSW)

Application SpaceWarp halves the frame rate requirement by generating intermediate frames through motion extrapolation. The application renders at half the display rate (e.g., 36 fps instead of 72 fps), and the runtime synthesizes the missing frames.

### When to Use

- Complex scenes that cannot maintain full frame rate
- Visually rich environments with limited fast motion
- Applications where slight extrapolation artifacts are acceptable

### When to Avoid

- Fast-moving content (sports, action games)
- Fine UI text that may exhibit artifacts
- Applications requiring precise per-frame input response

### How to Enable

Set **Vulkan** as the only Android graphics API and enable the XR plug-in's Space Warp feature. Follow the [Unity Application SpaceWarp setup](https://developers.meta.com/horizon/documentation/unity/unity-asw/) for your Unity and render pipeline versions before enabling it at runtime.

```csharp
// Enable Application SpaceWarp
OVRManager.SetSpaceWarp(true);

// Your application must provide motion vectors for correct extrapolation.
// URP must be configured to output motion vectors.
// Set the target frame rate to half the display rate:
Application.targetFrameRate = 36; // For 72 Hz display
```

### Motion Vector Requirements

AppSW requires accurate motion vectors to extrapolate frames. Ensure:
- URP motion vector pass is enabled
- All moving objects have correct motion vector output
- Shader Graph materials have motion vector output enabled
- Skinned meshes output per-vertex motion vectors

## Dynamic Resolution

Dynamic resolution automatically adjusts the render target resolution to maintain a stable frame rate. When GPU load is high, it reduces resolution; when there is headroom, it increases resolution back toward the target.

### How to Enable

For startup, enable **Dynamic Resolution** and set the scale bounds on the rig’s `OVRManager` in the Inspector. On supported Android XR configurations, startup allocates the eye textures at the maximum scale and sets the active URP asset’s render scale when using URP. Higher maximum scales can use more memory. To enable viewport scaling at runtime without reallocating the eye textures, wait until the manager initializes:

```csharp
var manager = OVRManager.instance;
if (manager != null)
{
    manager.minDynamicResolutionScale = 0.7f;
    manager.enableDynamicResolution = true;
}
```

The property-only path scales the viewport within the existing eye-texture allocation. Setting `maxDynamicResolutionScale` alone does not cap the viewport below that allocation.

> With Meta XR Core SDK v209 or later on a supported Android XR configuration, set `manager.maxDynamicResolutionScale` to the desired allocation scale and call `manager.EnableDynamicResolution(reallocateToMaxRes: true)`. This sets `XRSettings.eyeTextureResolutionScale` and, when URP is active, the active `UniversalRenderPipelineAsset.renderScale` to that scale. A larger allocation can increase memory use.

Combine with FFR for maximum GPU flexibility — FFR reduces edges while dynamic resolution adjusts overall pixel count.

## Compositor Layers

Compositor layers (also called overlay/underlay layers) are rendered directly by the VR compositor at the display's native resolution, bypassing the application's render pipeline entirely.

### Benefits

- **No lens distortion**: Text and UI rendered at native panel resolution
- **No aliasing from eye buffer sampling**: Crisp edges
- **No additional GPU cost**: Composited by the VR runtime

### Use Cases

- UI panels and menus
- Video players (360 and flat)
- Cockpit instruments
- Heads-up displays
- Loading screens

### Implementation

```csharp
// Add OVROverlay component to a quad
// Set the texture directly on the overlay
OVROverlay overlay = gameObject.AddComponent<OVROverlay>();
overlay.currentOverlayType = OVROverlay.OverlayType.Overlay;
overlay.compositionDepth = 0;
overlay.currentOverlayShape = OVROverlay.OverlayShape.Quad;
overlay.textures = new Texture[] { uiRenderTexture };
```

### Limitations

- Limited number of layers (16 maximum, recommend using < 4 for performance)
- Each layer has a small CPU cost for composition
- Cannot apply post-processing or custom rendering effects
- Overlay layers always render on top; underlay layers render behind the eye buffer

## Vulkan vs OpenGL ES

**Vulkan is recommended for Meta VR development.**

| Feature | Vulkan | OpenGL ES |
|---------|--------|-----------|
| CPU overhead | Lower | Higher |
| Multi-threaded rendering | Yes | Limited |
| Compute shaders | Full support | Limited |
| Memory management | Explicit (better control) | Driver-managed |
| Unity AppSW support | Yes, with AppSW setup | No |
| Recommendation | Primary | Fallback only |

### How to Configure

1. Go to **Player Settings > Other Settings > Graphics APIs**
2. Remove "OpenGLES3" and ensure "Vulkan" is first in the list
3. Test thoroughly — some older plugins may not support Vulkan

## URP Settings for Meta VR

### URP Asset Configuration

```
Rendering:
  Render Scale: 1.0 (adjust with dynamic resolution)
  HDR: OFF (significant performance cost, not needed for most VR)
  MSAA: 4x (or 2x for performance-critical apps)
  Render Scale: 1.0

Quality:
  Anti Aliasing (MSAA): 4x
  SRP Batcher: ON
  Dynamic Batching: ON
  GPU Instancing: ON

Lighting:
  Main Light: Per Pixel
  Additional Lights: Per Vertex or Disabled
  Additional Lights Count: 2-4 maximum
  Cast Shadows: OFF for additional lights

Shadows:
  Max Distance: 20-30m (keep short for VR)
  Cascade Count: 1 (never use multiple cascades on Meta VR)
  Shadow Resolution: 1024 (2048 maximum)

Post-processing:
  Grading Mode: LDR
  Volume Update Mode: Via Scripting (to control when volumes update)
  Disable all post-processing effects unless absolutely necessary
```

### What to Disable

- **Depth Texture**: Disable unless required (adds a render pass)
- **Opaque Texture**: Disable unless required (adds a copy pass)
- **HDR**: Disable (expensive format conversion and tonemapping)
- **Screen-space shadows**: Never use on Meta VR
- **SSAO**: Never use on Meta VR
- **Bloom**: Avoid unless critical to art direction (use sparingly)

## Shader Guidelines

### Shader Selection

| Shader | Cost | Use Case |
|--------|------|----------|
| URP/Unlit | Cheapest | UI, skyboxes, pre-baked objects |
| URP/Simple Lit | Low | Most game objects, Blinn-Phong lighting |
| URP/Lit | Medium | Hero objects, characters needing PBR |
| URP/Baked Lit | Low | Lightmapped objects with no dynamic lighting |
| Standard (Built-in) | High | Prefer a compatible mobile shader in Built-in projects |
| Custom | Varies | Optimize for mobile ALU budget |

### Custom Shader Best Practices

```hlsl
// DO: Keep ALU operations minimal
half4 frag(Varyings input) : SV_Target
{
    half4 baseColor = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
    half3 lighting = input.vertexLighting; // Per-vertex lighting
    return half4(baseColor.rgb * lighting, baseColor.a);
}

// DON'T: Complex per-pixel operations
half4 frag(Varyings input) : SV_Target
{
    // Avoid: multiple texture samples, complex math, branching
    half4 base = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, input.uv);
    half4 normal = SAMPLE_TEXTURE2D(_NormalMap, sampler_NormalMap, input.uv);
    half4 specular = SAMPLE_TEXTURE2D(_SpecMap, sampler_SpecMap, input.uv);
    half4 emission = SAMPLE_TEXTURE2D(_EmissionMap, sampler_EmissionMap, input.uv);
    half ao = SAMPLE_TEXTURE2D(_AOMap, sampler_AOMap, input.uv).r;
    // ... expensive PBR calculations ...
}
```

### Rules for Meta VR Shaders

1. Limit texture samples to 3-4 per fragment shader
2. Use `half` precision instead of `float` wherever possible
3. Avoid branching (`if`, `switch`) in fragment shaders
4. Move calculations to the vertex shader when possible
5. Avoid `discard`/`clip` unless using alpha cutout (prevents early-Z)
6. Do not use procedural noise or complex math functions in fragment shaders

## MSAA (Multi-Sample Anti-Aliasing)

**4x MSAA is recommended for Meta VR. It is nearly free on tile-based GPUs when configured correctly.**

Meta VR uses a tile-based GPU architecture (Qualcomm Adreno). MSAA resolves within the tile memory and does not require an additional render pass, unlike post-process AA (FXAA, SMAA, TAA).

### Configuration

- In URP, start with **4x** MSAA in the URP Asset. In Built-in projects, check anti-aliasing for the active quality level rather than looking for a URP Asset. On Android with Built-in, Vulkan, multiview, and per-eye cameras, keep MSAA off if retaining that combination; the Project Setup Tool’s required per-eye-camera fix takes precedence over the usual MSAA recommendation.
- Do NOT use post-process anti-aliasing (FXAA, SMAA, TAA) — they require additional full-screen passes
- If 4x MSAA is too expensive, use 2x as a fallback
- Ensure render textures used for off-screen rendering also have MSAA if they feed into the main view

### Why Not Post-Process AA?

| Method | Cost | Quality on Meta VR |
|--------|------|-----------------|
| MSAA 4x | Near-zero on tile GPU | Excellent edge AA |
| FXAA | 1 full-screen pass | Blurs text and fine detail |
| SMAA | 2-3 full-screen passes | Too expensive for Meta VR |
| TAA | 1+ passes + history buffer | Ghosting, too expensive |
