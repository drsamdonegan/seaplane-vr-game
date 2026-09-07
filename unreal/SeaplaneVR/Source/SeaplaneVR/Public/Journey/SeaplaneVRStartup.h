#pragma once

namespace SeaplaneVRStartup
{
// A VR runtime's session focus is authoritative when available. The desktop
// mirror/log window may be inactive while the headset still owns the scene.
inline bool HasFocus(bool ApplicationActive,bool UsesVRFocus,bool HasVRFocus)
{ return UsesVRFocus ? HasVRFocus : ApplicationActive; }
constexpr float ReadySeconds=.35f;
}
