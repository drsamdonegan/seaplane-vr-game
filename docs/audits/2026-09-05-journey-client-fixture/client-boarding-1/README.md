# First rendered boarding client attempt

PID24480 loaded the correct fixture and JourneyGameMode. The active flat water
provider passed its initial readback. Production spawn refused PlayerStart:
its capsule did not meet clear supported floor checks. Consequently no explorer
spawned, and ClientBoarding failed before boarding/calibration/input assertions.
The native log requests exit status255. The launcher later hit an output-stream
sharing failure while hashing stdout, so its original manifest is INCOMPLETE;
no successful host verification or recovered native exit code is fabricated.

Raw report/log/result, original manifest and contemporaneous launcher/test/mode
source are preserved. Engine editor-only toolsets also emitted Python startup
errors in game mode and require separate correction. This attempt is not a
playability, graphics, physical-keyboard or headset pass. Retain it unchanged.
