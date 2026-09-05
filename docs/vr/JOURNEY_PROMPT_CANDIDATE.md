# Journey prompt presentation candidate

This source supplies a native default for the formerly unimplemented prompt event.
The state machine, input ownership and fade/confirmation conditions are unchanged.

VR uses a face-locked quad stereo layer 1.5 m ahead and 25 cm below eye level, sized
110 x 27.5 cm, with an opaque dark 1024 x 256 canvas texture. It is composed separately
from the fading world. Desktop development mode uses the same text renderer in a HUD.
There is no input widget, focus capture or second confirmation/control route. Boarding,
calibration, approach and suspension instructions persist; routine on-foot/seated hints
expire after eight seconds. Textures update only on changed text. Render resources are
not allocated in desktop or non-rendering physics test contexts.

The Explorer adds this layer to its HMD component and changes OnJourneyPrompt to a
BlueprintNativeEvent. Any future Blueprint override must call the parent implementation
to retain these prompts. The Journey game mode sets the desktop HUD class.

Source-only checkpoint: compile, rendered text wrapping, fade visibility, compositor
support/placement and actual headset legibility remain unverified. Root will build the
integrated editor target, retain focused journey checks, and inspect prompts during the
real client journey before treating this as a usable player UI.
