# Explosive gun rounds

A gun round hurts what it strikes with `m_fDamage`. An explosive round also sets off a warhead of the game where it strikes, on the ground as well as on a vehicle.

Set it on an `ISA_FC_AmmoData` in the aircraft's arsenal:

| Attribute | Meaning |
|---|---|
| `m_sWarhead` | A warhead prefab of the game with a trigger, for example `{627F225E34E4B5F1}Prefabs/Weapons/Warheads/Warhead_HEIT_M792.et` (the 25 mm HEI-T of the LAV-25). Empty: solid shot, as before. |
| `m_iWarheadEvery` | Only every this many rounds of that aircraft's gun sets one off, counted by its own magazine. A fast gun spawns many warheads in a long burst; 2 to 4 keeps the server light and still looks like a stream of hits. |

Only the server's copy of a round sets off its warhead, facing the way the round flew. The game is expected to carry the explosion to the clients, but this has **not been checked in multiplayer yet**. A prefab without a trigger does nothing.
