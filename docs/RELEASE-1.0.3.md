Draft, not released.

### Changes since 1.0.2

- **Less work for the processor:** the game's vector programs need fewer instructions, 1.5 to 5 % for the whole game. They also round as the console does, so single pixels differ from 1.0.1.
- **Scale with the FXC shader compiler (Windows):** 1.0.2 no longer prepares the shaders of the other scales at the start. The first switch to each other scale therefore makes the game stand still for some seconds or longer; after that, switching is quick.
