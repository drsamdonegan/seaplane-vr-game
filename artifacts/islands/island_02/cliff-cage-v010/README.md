# Rejected unbounded fracture-plane prototype

Both actual detail and wider direct-control images show severe overcutting:
large fracture planes remove the bedding far outside their intended footprints.
Do not integrate this geometry into the island or Unreal.

The implementation used finite offsets around an absolute tangent plane. Where
the original curved surface diverged from that plane, the envelope could remain
above the surface well outside the intended local region. Partition areas and
shared vertices can be numerically correct while the resulting shape is wrong.

Cage11 corrects this by expressing the side/depth envelope relative to the
original surface, while retaining an absolute plane for the cut's centre. It
requires the cut to return to the original surface at its boundary and remain
within an explicit erosion bound. Those checks precede another visual comparison.

The first build also exposed NumPy's batched linear-solve RHS shape requirement;
the failed implementation is `build-attempt-1.py`. Adding the explicit singleton
RHS dimension fixed that API error. The completed but visually rejected trial
has 30,371 vertices, 59,705 triangles and 100 fracture zones. Its two images,
configuration and open saved control object are preserved as failure evidence.

No full island source or native asset was changed. Canonical c26 was reopened
cleanly after each render. Controller: `gates/mcp/aaa03-cliff-cage-source-5`.
