# Camp canvas finish

The original canvas had broad cellular bump shading and visible fine interference bands.
Cloth02 replaces these with restrained lengthwise creases and filtered thread detail.
Cloth01 was rejected because it looked too smooth. Only one material slot changed;
the user's shortened, rickety jetty and all other scene fields remain intact.

![Packaged camp](runtime-camp-cloth-review-1-camp_close.png)

The ground checks found no floating tent hem: 129 samples sit 1.538–2.054 cm into the sand.
Six peg terrain heights differ from their source by at most 0.001106 cm. Geometry and
collision did not need changing. Both material copies compiled without errors.

Saved in editor 19284, reopened and verified in fresh editor 21668. Map SHA
5be8b5fdfacf5684fd1e4b2f0036ac99f7408f81403c5a47bb60d21ddcf302fd. 266 protected files and 31 unrelated/combat files remain exact.
No C++ or Blueprint change. Full current package source/cook/archive integrity and normal
player/aircraft/gangway/rival startup passed. Both launchers select new-island-camp-cloth-2.
Package SHA ab15dfb742a1df9cb211d5fb6b8e87c52774bdadad0b3e1d37e5fa2d0058ad2d.

Four 600-frame editor phases measured GPU medians 7.20155/7.2245/7.34325/7.1035 ms,
429 draws each. Packaged 1600×900 monoscopic views: camp_close 4.8425 ms; cloth_detail 4.3827 ms; beach_to_water 11.0643 ms. These are local observations,
not a 90 Hz or headset claim. Three samples of the 48 moving native frames were inspected.

202 raw records and 14 actually viewed images are retained in
evidence-manifest.json and the hash-verified raw-evidence.zip. The ground still has an
explicit capture-order limitation in visual-review.json; it is not a material comparison.

This is a local improvement, not completed AAA acceptance. Raised seams, simple bedroll
ends and the overall tent silhouette need further judgment in the integrated arrival.
Next inspect the arch, lagoon, vegetation, beach and short jetty together in motion.
