# Blocking compatibility findings (B000)
Source review at Radical 034fb1d62d6c2940449c0c521c55862f0644258c and fork base 08b25f48af5dffc3d4a8b05afc72058e310d9f9f.

## P0: 3D physics
CityCharacter.cs calls Physics.RaycastAll, Physics.Raycast, Physics.OverlapBoxNonAlloc with layer masks and QueryTriggerInteraction.Collide; also Physics2D.OverlapPoint for UI. Radical runtime/bindings/box_collider.cpp explicitly states it has no 3D physics and raycasts and contacts are not modelled. Its BoxCollider supports bounds/ClosestPoint only. Therefore the current engine cannot be assumed to support city navigation even if the title screen renders.
Required: enumerate serialized collider types (including meshes, spheres, capsules if present); implement Unity 2017-compatible icall signatures and RaycastHit field/ABI layout; filtered 3D ray/box overlap queries with correct layer mask, trigger mode, active state, transform and nonalloc semantics. Use test fixtures and PC reference captures before declaring compatibility. Do not replace queries with unconditional misses. Consider a query-only broadphase before adding a full physics engine, if the asset and call audit permits.

## P0: data and legacy API
Unity 2017.4 uses old serialized data and engine icall signatures. Existing Radical direct-Mono precedent uses Unity 6000.3. Exact type tree is necessary but not sufficient; verify serialized shaders, mesh, animation, particles, audio and script metadata. Inspect IL for all actual Unity internal calls and native imports. Do not globally gate missing methods or redirect arbitrary old signatures to newer ones.

## P0: shaders
The fork has tk2d, toon, transparency, glow, masks, TMP shaders and custom blend passes. Existing PC HLSL is not Vita GXP. First capture exact shader pass, keywords, vertex semantics and reflection; write port Cg and test compare. No custom shader mapping is currently implemented.

## P1: controls and saves
PortPointer currently reads Input.GetMouseButton*, and PortKeyMove uses WASD/arrows. InputHelper also accesses Input.touches. Map Vita touch + left stick/D-pad through a single input route; check TapGesture, drag, release, pinching, UI and city. Avoid duplicate tap delivery.
SaveUtility uses Environment.SpecialFolder.MyDocuments, Application.persistentDataPath and legacy migration. Use a Vita-local sandbox path (and test atomic write/restore), preserve key names and save schema; do not rewrite desktop behavior globally.

## P1: platform and middleware
TouchScript, DOTween, Newtonsoft.Json, old TMPro, UnityEngine.UI, native mobile plugins and video need dependency and execution audits. Stub only confirmed optional platform services, not gameplay.
