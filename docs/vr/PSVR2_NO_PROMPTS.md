# All tips and grey panel disabled

The user explicitly requested removal of ALL tips and the entire grey text box, permanently, on September 9. This supersedes earlier guides describing visible boarding, tracking, selection, seat, recovery and flight prompts.

`UJourneyPromptLayer` remains as a reflected compatibility component for saved assets, but allocates no render target, exposes no prompt text and never becomes visible. Both prompt/tutorial entry points discard text. Its tick forces it hidden even after an external visibility change. The desktop HUD and static drawing helper also draw no panel. Controller callouts retain only button names, with action tips removed.

Controls, cockpit labels, pointers, teleport targeting, readiness checks and existing explicit confirmation actions are unchanged. Diagnostics continue in the game log. Seat-position refusal still preserves the world view and flight controls, without an on-screen explanation.

The updated PromptLifecycle test submits persistent/transient messages and tutorials repeatedly, attempts to restore visibility, and verifies no render target or visible/text content can return. Build/test/package evidence is under `logs/psvr2-no-prompts/`.

Editor builds pass. The first focused run passed 17 of 18 checks; the old FlightGuide test still expected visible text. After updating those two obsolete assertions, both FlightGuide and PromptLifecycle pass in `tests-2/index.json`. Other checks from the first run remain passing. The legacy standalone JourneyClientBoarding visual harness also contains old visible-prompt expectations and has not been rerun or claimed passing for this UI change; it needs a separate diagnostics-based migration before use.

Development package `no-prompts-1` succeeds from `611b99ba`, with all 166 source/config/shader/project inputs unchanged during packaging and archived renderer equal to the built executable. The launcher selects this package. `headset-run-1` is the fresh restarted game; previous sound/control/seat fixes remain included.
