## Battle Gear 3 v1.0.2

### Changes since 1.0.1

- **Windows:** if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first manual switch to a different scale can take longer. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.
