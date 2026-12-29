## Battle Gear 3 v1.0.2

### Changes since 1.0.1

- **Windows:** if Direct3D 12 falls back to the older FXC shader compiler, startup now skips shaders for unused resolutions. The first switch to each other scale then makes the game stand still for some seconds or longer; after that, switching is quick. Auto keeps its fast return to 1×. DXC, Vulkan and Metal keep their existing behavior.
- **Less work for the processor:** the game's vector programs need fewer instructions, 1.5 to 5 % for the whole game. They also round as the console does, so single pixels differ from 1.0.1.
