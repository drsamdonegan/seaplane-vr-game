# Reference frames — NOT ON DISK

**This directory is empty, and that is a blocker for one part of the loop.**

The five reference frames exist only as images pasted into the chat that started this project.
I can see them; I have no way to write them to disk. There is no tool in this environment that
exports a conversation image to a file.

## What this blocks

Protocol §04 Step 4 and §07: the audit is supposed to hand a subagent **paired** images —
`docs/reference/ref-NN.png` beside the matching render — and ask what differs. Comparing a render
against a *remembered impression* of a painting is a different and much weaker task; an auditor
doing that will almost always report that it looks fine.

Everything else runs. The build gates, the EditMode tests and `tools/shot_stats.py` all measure
the renders directly and need no reference file. What is missing is the side-by-side.

## What to do

Save the five frames here, at these exact names. The screenshotter already names its output to
make the pairing unambiguous.

| save as | what it shows | pairs with the render |
|---|---|---|
| `ref-01.png` | the whole island from open water, cliff-girt, one higher knoll, the slot barely a notch | `ref01-island-from-sea.png` |
| `ref-02.png` | the amphitheatre from the water — bedding, overhang shade, the keyhole above | `ref02-amphitheatre-from-water.png` |
| `ref-03.png` | the slot as a dark tunnel, bright rock at the far end | `ref03-through-slot.png` |
| `ref-04.png` | straight down into the cove — canopy, dark overhang ring, water gradient, sand | `ref04-aerial-into-cove.png` |
| `ref-05.png` | the keyhole from the sand, rim trees leaning in, one cumulus in the gap | `ref05-beach-lookup.png` |

Once they are here, `harness.ps1 -Task preflight` stops warning about it, and the paired audit
can run.

## A note on ref-03

Read that pairing with suspicion whichever way round you compare it. The slot shot is close to
pure silhouette, so it hides bedding, plants, canopy and every texture fault in the project.
It passing means very little.
