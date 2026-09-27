import importlib.util as i

def main(N,mode,run_id):
    sub='rock-patch-v007'
    if mode.startswith('DISTANT_BRANCH1_'):
        sub='distant-branches-v001';mode=mode.removeprefix('DISTANT_BRANCH1_')
    elif mode.startswith('HOME_FOLIAGE_LOD1_'):
        sub='home-foliage-lod-v001';mode=mode.removeprefix('HOME_FOLIAGE_LOD1_')
    elif mode.startswith('NEAR_LEAF_FAMILY1_'):
        sub='near-leaf-family-v001';mode=mode.removeprefix('NEAR_LEAF_FAMILY1_')
    elif mode.startswith('NEAR_LEAF1_'):
        sub='near-leaf-geometry-v001';mode=mode.removeprefix('NEAR_LEAF1_')
    elif mode.startswith('HOME_APPROACH1_'):
        sub='home-approach-cost-v001';mode=mode.removeprefix('HOME_APPROACH1_')
    elif mode.startswith('HOME_ROOT1_'):
        sub='home-root-identity-v001';mode=mode.removeprefix('HOME_ROOT1_')
    elif mode.startswith('HOME_WIND1_'):
        sub='home-wind-distance-v001';mode=mode.removeprefix('HOME_WIND1_')
    elif mode.startswith('HOME_COST1_'):
        sub='home-render-cost-v001';mode=mode.removeprefix('HOME_COST1_')
    elif mode.startswith('SKY_STREAK1_'):
        sub='sky-streak-v001';mode=mode.removeprefix('SKY_STREAK1_')
    elif mode.startswith('LIGHT_EVEN1_'):
        sub='cliff-light-even-v001';mode=mode.removeprefix('LIGHT_EVEN1_')
    elif mode.startswith('LIGHT_DELIVERY1_'):
        sub='cliff-light-delivery-v001';mode=mode.removeprefix('LIGHT_DELIVERY1_')
    elif mode.startswith('LIGHT_COVERAGE1_'):
        sub='cliff-light-coverage-v001';mode=mode.removeprefix('LIGHT_COVERAGE1_')
    elif mode.startswith('BEACH_DELIVERY1_'):
        sub='beach-delivery-v001';mode=mode.removeprefix('BEACH_DELIVERY1_')
    elif mode.startswith('BEACH_OUTPUT1_'):
        sub='beach-output-v001';mode=mode.removeprefix('BEACH_OUTPUT1_')
    elif mode.startswith('BEACH_BANK1_'):
        sub='beach-bank-v001';mode=mode.removeprefix('BEACH_BANK1_')
    elif mode.startswith('VOLUME_DELIVERY1_'):
        sub='volume-delivery-v001';mode=mode.removeprefix('VOLUME_DELIVERY1_')
    elif mode.startswith('ARCH_TRANSMISSION1_'):
        sub='arch-transmission-v001';mode=mode.removeprefix('ARCH_TRANSMISSION1_')
    elif mode.startswith('REFLECTION_PARALLAX1_'):
        sub='reflection-parallax-v001';mode=mode.removeprefix('REFLECTION_PARALLAX1_')
    elif mode.startswith('ARCH_DELIVERY1_'):
        sub='arch-delivery-v001';mode=mode.removeprefix('ARCH_DELIVERY1_')
    elif mode.startswith('ARCH_SHADER1_'):
        sub='arch-shader-v001';mode=mode.removeprefix('ARCH_SHADER1_')
    elif mode.startswith('ARCH_CONTINUITY1_'):
        sub='arch-continuity-v001';mode=mode.removeprefix('ARCH_CONTINUITY1_')
    elif mode.startswith('ARCH_LOCAL1_'):
        sub='arch-junction-local-v001';mode=mode.removeprefix('ARCH_LOCAL1_')
    elif mode.startswith('JUNCTION_MATERIAL1_'):
        sub='arch-junction-material-v001';mode=mode.removeprefix('JUNCTION_MATERIAL1_')
    elif mode.startswith('ARCH_JUNCTION1_'):
        sub='arch-junction-rebuild-v001';mode=mode.removeprefix('ARCH_JUNCTION1_')
    elif mode.startswith('SHORE_EDGE_DIAG1_'):
        sub='shore-edge-diagnosis-v001';mode=mode.removeprefix('SHORE_EDGE_DIAG1_')
    elif mode.startswith('WATER_FACET_DELIVERY1_'):
        sub='water-facet-delivery-v001';mode=mode.removeprefix('WATER_FACET_DELIVERY1_')
    elif mode.startswith('WATER_FACET_QUAL1_'):
        sub='water-facet-qualification-v001';mode=mode.removeprefix('WATER_FACET_QUAL1_')
    elif mode.startswith('WATER_NORMAL1_'):
        sub='water-normal-diagnosis-v001';mode=mode.removeprefix('WATER_NORMAL1_')
    elif mode.startswith('WATER_SUN1_'):
        sub='water-sun-response-v001';mode=mode.removeprefix('WATER_SUN1_')
    elif mode.startswith('REFLECTION_DELIVERY1_'):
        sub='reflection-delivery-v001';mode=mode.removeprefix('REFLECTION_DELIVERY1_')
    elif mode.startswith('REFLECTION_FILTER1_'):
        sub='reflection-filter-v001';mode=mode.removeprefix('REFLECTION_FILTER1_')
    elif mode.startswith('COAST_WASH1_'):
        sub='integrated-view-audit-v001';mode=mode.removeprefix('COAST_WASH1_')
    elif mode.startswith('SOFT_LIGHT_DELIVERY1_'):
        sub='lagoon-light-delivery-v001';mode=mode.removeprefix('SOFT_LIGHT_DELIVERY1_')
    elif mode.startswith('LAGOON_LIGHT1_'):
        sub='lagoon-light-review-v001';mode=mode.removeprefix('LAGOON_LIGHT1_')
    elif mode.startswith('BEDROCK_SURFACE1_'):
        sub='bedrock-surface-v001';mode=mode.removeprefix('BEDROCK_SURFACE1_')
    elif mode.startswith('SEABED_VISIBILITY1_'):
        sub='seabed-visibility-v001';mode=mode.removeprefix('SEABED_VISIBILITY1_')
    elif mode.startswith('ARCH_FAIRING1_'):
        sub='arch-bed-fairing-v001';mode=mode.removeprefix('ARCH_FAIRING1_')
    elif mode.startswith('SHORE_RELEASE1_'):
        sub='shore-release-v001';mode=mode.removeprefix('SHORE_RELEASE1_')
    elif mode.startswith('SHORE_DELIVERY2_'):
        sub='shore-delivery-v002';mode=mode.removeprefix('SHORE_DELIVERY2_')
    elif mode.startswith('SHORE_EDGE1_'):
        sub='shore-edge-analysis-v001';mode=mode.removeprefix('SHORE_EDGE1_')
    elif mode.startswith('SHORE_GRADE1_'):
        sub='shore-grade-native-v001';mode=mode.removeprefix('SHORE_GRADE1_')
    elif mode.startswith('SHORE_BOUNDARY1_'):
        sub='shore-boundary-v001';mode=mode.removeprefix('SHORE_BOUNDARY1_')
    elif mode.startswith('CANOPY_DELIVERY1_'):
        sub='canopy-distance-delivery-v001';mode=mode.removeprefix('CANOPY_DELIVERY1_')
    elif mode.startswith('CANOPY_DISTANCE1_'):
        sub='canopy-distance-v001';mode=mode.removeprefix('CANOPY_DISTANCE1_')
    elif mode.startswith('TERRAIN_DELIVERY1_'):
        sub='terrain-distance-delivery-v001';mode=mode.removeprefix('TERRAIN_DELIVERY1_')
    elif mode.startswith('TERRAIN_DISTANCE1_'):
        sub='terrain-distance-v001';mode=mode.removeprefix('TERRAIN_DISTANCE1_')
    elif mode.startswith('AERIAL_COST1_'):
        sub='aerial-cost-v001';mode=mode.removeprefix('AERIAL_COST1_')
    elif mode.startswith('SHORE_ARRIVAL1_'):
        sub='shore-arrival-v001';mode=mode.removeprefix('SHORE_ARRIVAL1_')
    elif mode.startswith('SHALLOW_COLOUR1_'):
        sub='shallow-colour-v001';mode=mode.removeprefix('SHALLOW_COLOUR1_')
    elif mode.startswith('OCEAN_WAVE1_'):
        sub='ocean-wave-detail-v001';mode=mode.removeprefix('OCEAN_WAVE1_')
    elif mode.startswith('LAGOON_PALETTE1_'):
        sub='lagoon-palette-v001';mode=mode.removeprefix('LAGOON_PALETTE1_')
    elif mode.startswith('BEACH_REMESH1_'):
        sub='beach-remesh-integration-v001';mode=mode.removeprefix('BEACH_REMESH1_')
    elif mode.startswith('BEACH_APRON1_'):
        sub='beach-apron-v001';mode=mode.removeprefix('BEACH_APRON1_')
    elif mode.startswith('BEACH_INTEGRATION2_'):
        sub='beach-integration-v002';mode=mode.removeprefix('BEACH_INTEGRATION2_')
    elif mode.startswith('BEACH_GRADING2_'):
        sub='beach-grading-v002';mode=mode.removeprefix('BEACH_GRADING2_')
    elif mode.startswith('BEACH_TRANSITION1_'):
        sub='beach-transition-v001';mode=mode.removeprefix('BEACH_TRANSITION1_')
    elif mode.startswith('CAMP_DETAIL3_'):
        sub='camp-detail-v003';mode=mode.removeprefix('CAMP_DETAIL3_')
    elif mode.startswith('INTEGRATED_REVIEW1_'):
        sub='integrated-review-v001';mode=mode.removeprefix('INTEGRATED_REVIEW1_')
    elif mode.startswith('ARCH_NORMAL_STUDY1_'):
        sub='arch-normal-study-v001';mode=mode.removeprefix('ARCH_NORMAL_STUDY1_')
    elif mode.startswith('ARCH_SHADING_STUDY1_'):
        sub='arch-shading-study-v001';mode=mode.removeprefix('ARCH_SHADING_STUDY1_')
    elif mode.startswith('ARCH_CORNER_STUDY1_'):
        sub='arch-corner-study-v001';mode=mode.removeprefix('ARCH_CORNER_STUDY1_')
    elif mode.startswith('JOURNEY_REVIEW1_'):
        sub='journey-review-v001';mode=mode.removeprefix('JOURNEY_REVIEW1_')
    elif mode.startswith('ARCH_FOOTING1_'):
        sub='arch-footing-v001';mode=mode.removeprefix('ARCH_FOOTING1_')
    elif mode.startswith('HORIZON_WATER1_'):
        sub='horizon-water-v001';mode=mode.removeprefix('HORIZON_WATER1_')
    elif mode.startswith('ARCH_RELIEF1_'):
        sub='arch-relief-v001';mode=mode.removeprefix('ARCH_RELIEF1_')
    elif mode.startswith('ARCH_TALUS1_'):
        sub='arch-talus-v001';mode=mode.removeprefix('ARCH_TALUS1_')
    elif mode.startswith('ENTRANCE_REVIEW1_'):
        sub='entrance-review-v001';mode=mode.removeprefix('ENTRANCE_REVIEW1_')
    elif mode.startswith('ENTRANCE_FIELDS1_'):
        sub='entrance-fields-v001';mode=mode.removeprefix('ENTRANCE_FIELDS1_')
    elif mode.startswith('SHORE_REVIEW1_'):
        sub='shore-review-v001';mode=mode.removeprefix('SHORE_REVIEW1_')
    elif mode.startswith('COMPACT_DELIVERY1_'):
        sub='compact-shrub-delivery-v001';mode=mode.removeprefix('COMPACT_DELIVERY1_')
    elif mode.startswith('COMPACT_SHRUB1_'):
        sub='compact-shrub-v001';mode=mode.removeprefix('COMPACT_SHRUB1_')
    elif mode.startswith('LEDGE_GROUPING1_'):
        sub='ledge-grouping-v001';mode=mode.removeprefix('LEDGE_GROUPING1_')
    elif mode.startswith('SHRUB_DELIVERY1_'):
        sub='shrub-detail-delivery-v001';mode=mode.removeprefix('SHRUB_DELIVERY1_')
    elif mode.startswith('SHRUB_DETAIL1_'):
        sub='shrub-detail-review-v001';mode=mode.removeprefix('SHRUB_DETAIL1_')
    elif mode.startswith('CLIFFSIDE_DELIVERY1_'):
        sub='cliffside-growth-delivery-v001';mode=mode.removeprefix('CLIFFSIDE_DELIVERY1_')
    elif mode.startswith('COMPOSITION_REVIEW1_'):
        sub='composition-review-v001';mode=mode.removeprefix('COMPOSITION_REVIEW1_')
    elif mode.startswith('BEACH_STONE_DELIVERY1_'):
        sub='beach-stone-delivery-v001';mode=mode.removeprefix('BEACH_STONE_DELIVERY1_')
    elif mode.startswith('BEACH_LIMESTONE1_'):
        sub='beach-limestone-v001';mode=mode.removeprefix('BEACH_LIMESTONE1_')
    elif mode.startswith('BEACH_LIGHT_DELIVERY1_'):
        sub='beach-light-delivery-v001';mode=mode.removeprefix('BEACH_LIGHT_DELIVERY1_')
    elif mode.startswith('BEACH_SURFACE1_'):
        sub='beach-surface-v001';mode=mode.removeprefix('BEACH_SURFACE1_')
    elif mode.startswith('SUNLIGHT_DELIVERY1_'):
        sub='sunlight-delivery-v001';mode=mode.removeprefix('SUNLIGHT_DELIVERY1_')
    elif mode.startswith('LAGOON_SUNLIGHT1_'):
        sub='lagoon-sunlight-v001';mode=mode.removeprefix('LAGOON_SUNLIGHT1_')
    elif mode.startswith('REFLECTED_CAUSTICS1_'):
        sub='reflected-caustics-v001';mode=mode.removeprefix('REFLECTED_CAUSTICS1_')
    elif mode.startswith('LAGOON_LOAD1_'):
        sub='lagoon-load-v001';mode=mode.removeprefix('LAGOON_LOAD1_')
    elif mode.startswith('LAGOON_SURFACE1_'):
        sub='lagoon-surface-v001';mode=mode.removeprefix('LAGOON_SURFACE1_')
    elif mode.startswith('WOODLAND_DELIVERY1_'):
        sub='woodland-delivery-v001';mode=mode.removeprefix('WOODLAND_DELIVERY1_')
    elif mode.startswith('WOODLAND_REVIEW1_'):
        sub='woodland-review-v001';mode=mode.removeprefix('WOODLAND_REVIEW1_')
    elif mode.startswith('CAMP_REVIEW1_'):
        sub='camp-review-v001';mode=mode.removeprefix('CAMP_REVIEW1_')
    elif mode.startswith('CAMP_GEOMETRY2_'):
        sub='camp-geometry-v002';mode=mode.removeprefix('CAMP_GEOMETRY2_')
    elif mode.startswith('SUBSTRATE1_'):
        sub='substrate-light-v001';mode=mode.removeprefix('SUBSTRATE1_')
    elif mode.startswith('PASSAGE_SLOPE1_'):
        sub='passage-slope-native-v001';mode=mode.removeprefix('PASSAGE_SLOPE1_')
    elif mode.startswith('COAST_SEAM1_'):
        sub='coast-seam-v001';mode=mode.removeprefix('COAST_SEAM1_')
    elif mode.startswith('COASTAL_BOULDERS1_'):
        sub='coastal-boulders-v001';mode=mode.removeprefix('COASTAL_BOULDERS1_')
    elif mode.startswith('COAST_CONTINUITY1_'):
        sub='coast-continuity-v001';mode=mode.removeprefix('COAST_CONTINUITY1_')
    elif mode.startswith('ENVELOPE_DELIVERY1_'):
        sub='coastal-envelope-delivery-v001';mode=mode.removeprefix('ENVELOPE_DELIVERY1_')
    elif mode.startswith('COHERENT_OFFSHORE1_'):
        sub='coherent-offshore-v001';mode=mode.removeprefix('COHERENT_OFFSHORE1_')
    elif mode.startswith('WATER_DELIVERY1_'):
        sub='coherent-water-delivery-v001';mode=mode.removeprefix('WATER_DELIVERY1_')
    elif mode.startswith('SHALLOW_TRANSMISSION1_'):
        sub='shallow-transmission-v001';mode=mode.removeprefix('SHALLOW_TRANSMISSION1_')
    elif mode.startswith('COAST_BOUNDARY1_'):
        sub='coast-boundary-v001';mode=mode.removeprefix('COAST_BOUNDARY1_')
    elif mode.startswith('ARCH_RECESS1_'):
        sub='arch-recess-v001';mode=mode.removeprefix('ARCH_RECESS1_')
    elif mode.startswith('COAST_SUBSTRATE1_'):
        sub='coast-substrate-v001';mode=mode.removeprefix('COAST_SUBSTRATE1_')
    elif mode.startswith('COAST_DIAGNOSTIC1_'):
        sub='coast-diagnostic-v001';mode=mode.removeprefix('COAST_DIAGNOSTIC1_')
    elif mode.startswith('COAST_FINISH1_'):
        sub='coast-finish-v001';mode=mode.removeprefix('COAST_FINISH1_')
    elif mode.startswith('LEAF_SILHOUETTE1_'):
        sub='leaf-silhouette-v001';mode=mode.removeprefix('LEAF_SILHOUETTE1_')
    elif mode.startswith('BEACH_INTEGRATION1_'):
        sub='beach-integration-v001';mode=mode.removeprefix('BEACH_INTEGRATION1_')
    elif mode.startswith('COAST_COLUMN1_'):
        sub='coast-column-v001';mode=mode.removeprefix('COAST_COLUMN1_')
    elif mode.startswith('COAST_FRACTURE1_'):
        sub='coast-fracture-v001';mode=mode.removeprefix('COAST_FRACTURE1_')
    elif mode.startswith('COAST_TRANSITION1_'):
        sub='coast-transition-v001';mode=mode.removeprefix('COAST_TRANSITION1_')
    elif mode.startswith('COAST_DEPTH1_'):
        sub='coast-depth-v001';mode=mode.removeprefix('COAST_DEPTH1_')
    elif mode.startswith('COAST_OPTICS1_'):
        sub='coast-optics-v001';mode=mode.removeprefix('COAST_OPTICS1_')
    elif mode.startswith('COAST_SHELF1_'):
        sub='coast-shelf-v001';mode=mode.removeprefix('COAST_SHELF1_')
    elif mode.startswith('CANOPY_DELIVERY1_'):
        sub='canopy-delivery-v001';mode=mode.removeprefix('CANOPY_DELIVERY1_')
    elif mode.startswith('FOLIAGE_EDGE1_'):
        sub='foliage-edge-v001';mode=mode.removeprefix('FOLIAGE_EDGE1_')
    elif mode.startswith('CANOPY_FILL1_'):
        sub='canopy-fill-v001';mode=mode.removeprefix('CANOPY_FILL1_')
    elif mode.startswith('ENTRANCE_DELIVERY1_'):
        sub='entrance-delivery-v001';mode=mode.removeprefix('ENTRANCE_DELIVERY1_')
    elif mode.startswith('WATER_MOUTH1_'):
        sub='water-mouth-v001';mode=mode.removeprefix('WATER_MOUTH1_')
    elif mode.startswith('BED_APRON1_'):
        sub='bed-apron-v001';mode=mode.removeprefix('BED_APRON1_')
    elif mode.startswith('WATER_EXIT2_'):
        sub='water-exit-v002';mode=mode.removeprefix('WATER_EXIT2_')
    elif mode.startswith('WATER_EXIT1_'):
        sub='water-exit-v001';mode=mode.removeprefix('WATER_EXIT1_')
    elif mode.startswith('WATER_DELIVERY1_'):
        sub='coherent-water-delivery-v001';mode=mode.removeprefix('WATER_DELIVERY1_')
    elif mode.startswith('WATER_BAND1_'):
        sub='water-band-v001';mode=mode.removeprefix('WATER_BAND1_')
    elif mode.startswith('ARRIVAL_REVIEW1_'):
        sub='arrival-review-v001';mode=mode.removeprefix('ARRIVAL_REVIEW1_')
    elif mode.startswith('CAMP_FINISH1_'):
        sub='camp-finish-v001';mode=mode.removeprefix('CAMP_FINISH1_')
    elif mode.startswith('JETTY_SHAPE2_'):
        sub='jetty-shape-v002';mode=mode.removeprefix('JETTY_SHAPE2_')
    elif mode.startswith('JETTY_SURFACE1_'):
        sub='jetty-surface-v001';mode=mode.removeprefix('JETTY_SURFACE1_')
    elif mode.startswith('CANOPY_FINISH1_'):
        sub='canopy-finish-v001';mode=mode.removeprefix('CANOPY_FINISH1_')
    elif mode.startswith('SHORELINE_FORM1_'):
        sub='shoreline-form-v001';mode=mode.removeprefix('SHORELINE_FORM1_')
    elif mode.startswith('BEACH_EDGE1_'):
        sub='beach-edge-v001';mode=mode.removeprefix('BEACH_EDGE1_')
    elif mode.startswith('WATER_SKY1_'):
        sub='water-sky-v001';mode=mode.removeprefix('WATER_SKY1_')
    elif mode.startswith('SKY_COMPOSITION1_'):
        sub='sky-composition-v001';mode=mode.removeprefix('SKY_COMPOSITION1_')
    elif mode.startswith('REEF_BED2_'):
        sub='reef-bed-v002';mode=mode.removeprefix('REEF_BED2_')
    elif mode.startswith('REEF_BED1_'):
        sub='reef-bed-v001';mode=mode.removeprefix('REEF_BED1_')
    elif mode.startswith('LAGOON_VOLUME1_'):
        sub='lagoon-volume-v001';mode=mode.removeprefix('LAGOON_VOLUME1_')
    elif mode.startswith('LAGOON_READABILITY1_'):
        sub='lagoon-readability-v001';mode=mode.removeprefix('LAGOON_READABILITY1_')
    elif mode.startswith('BEACH_TUFTS2_'):
        sub='beach-tufts-v002';mode=mode.removeprefix('BEACH_TUFTS2_')
    elif mode.startswith('BEACH_TUFTS1_'):
        sub='beach-tufts-v001';mode=mode.removeprefix('BEACH_TUFTS1_')
    elif mode.startswith('WATER_RADIANCE1_'):
        sub='water-radiance-v001';mode=mode.removeprefix('WATER_RADIANCE1_')
    elif mode.startswith('BEACH_OCCLUSION1_'):
        sub='beach-occlusion-v001';mode=mode.removeprefix('BEACH_OCCLUSION1_')
    elif mode.startswith('SHORE_CONTACT2_'):
        sub='shore-contact-v002';mode=mode.removeprefix('SHORE_CONTACT2_')
    elif mode.startswith('TREE_BREEZE1_'):
        sub='tree-breeze-v001';mode=mode.removeprefix('TREE_BREEZE1_')
    elif mode.startswith('FOLIAGE_TRANSITION1_'):
        sub='foliage-transition-v001';mode=mode.removeprefix('FOLIAGE_TRANSITION1_')
    elif mode.startswith('SEDIMENT_MOSAIC1_'):
        sub='sediment-mosaic-v001';mode=mode.removeprefix('SEDIMENT_MOSAIC1_')
    elif mode.startswith('WEATHERED_STONES1_'):
        sub='weathered-stones-v001';mode=mode.removeprefix('WEATHERED_STONES1_')
    elif mode.startswith('WATER_CONTINUITY1_'):
        sub='water-continuity-v001';mode=mode.removeprefix('WATER_CONTINUITY1_')
    elif mode.startswith('TWIG_CONTINUITY1_'):
        sub='twig-continuity-v001';mode=mode.removeprefix('TWIG_CONTINUITY1_')
    elif mode.startswith('SHELF_TRANSITION1_'):
        sub='shelf-transition-v001';mode=mode.removeprefix('SHELF_TRANSITION1_')
    elif mode.startswith('SHORE_INTEGRATION1_'):
        sub='shore-integration-v001';mode=mode.removeprefix('SHORE_INTEGRATION1_')
    elif mode.startswith('FOLIAGE_NORMALS1_'):
        sub='foliage-normals-v001';mode=mode.removeprefix('FOLIAGE_NORMALS1_')
    elif mode.startswith('REEF_CLUSTERS1_'):
        sub='reef-clusters-v001';mode=mode.removeprefix('REEF_CLUSTERS1_')
    elif mode.startswith('SHORE_PATTERN1_'):
        sub='shore-pattern-v001';mode=mode.removeprefix('SHORE_PATTERN1_')
    elif mode.startswith('CANOPY_VOLUME1_'):
        sub='canopy-volume-v001';mode=mode.removeprefix('CANOPY_VOLUME1_')
    elif mode.startswith('WATER_FILTER1_'):
        sub='water-filter-v001';mode=mode.removeprefix('WATER_FILTER1_')
    elif mode.startswith('REEF_SHELF1_'):
        sub='reef-shelf-v001';mode=mode.removeprefix('REEF_SHELF1_')
    elif mode.startswith('LOOK_INTEGRATION1_'):
        sub='look-integration-v001';mode=mode.removeprefix('LOOK_INTEGRATION1_')
    elif mode.startswith('GRASS_COVERAGE1_'):
        sub='grass-coverage-v001';mode=mode.removeprefix('GRASS_COVERAGE1_')
    elif mode.startswith('BEACH_GRASS1_'):
        sub='beach-grass-v001';mode=mode.removeprefix('BEACH_GRASS1_')
    elif mode.startswith('BEACH_FOOT2_'):
        sub='beach-foot-v001/transition-v002';mode=mode.removeprefix('BEACH_FOOT2_')
    elif mode.startswith('BEACH_FOOT1_'):
        sub='beach-foot-v001';mode=mode.removeprefix('BEACH_FOOT1_')
    elif mode.startswith('BEACH_SCATTER1_'):
        sub='beach-scatter-v001';mode=mode.removeprefix('BEACH_SCATTER1_')
    elif mode.startswith('JETTY_FINISH1_'):
        sub='jetty-finish-v001';mode=mode.removeprefix('JETTY_FINISH1_')
    elif mode.startswith('LEAF_SHADE1_'):
        sub='leaf-shade-v001';mode=mode.removeprefix('LEAF_SHADE1_')
    elif mode.startswith('WATER_BAKE1_'):
        sub='water-bake-v001';mode=mode.removeprefix('WATER_BAKE1_')
    elif mode.startswith('WATER_PLANAR1_'):
        sub='water-planar-v001';mode=mode.removeprefix('WATER_PLANAR1_')
    elif mode.startswith('WATER_FIELDS1_'):
        sub='water-fields-v001';mode=mode.removeprefix('WATER_FIELDS1_')
    elif mode.startswith('CROWN_LOD1_'):
        sub='crown-lod-v001';mode=mode.removeprefix('CROWN_LOD1_')
    elif mode.startswith('LEAF_POLISH1_'):
        sub='leaf-polish-v001';mode=mode.removeprefix('LEAF_POLISH1_')
    elif mode.startswith('WATER_REFLECTION1_'):
        sub='water-reflection-v001';mode=mode.removeprefix('WATER_REFLECTION1_')
    elif mode.startswith('SHORE_FINISH1_'):
        sub='shore-finish-v001';mode=mode.removeprefix('SHORE_FINISH1_')
    elif mode.startswith('BEACH_PROFILE2_'):
        sub='beach-profile-v002';mode=mode.removeprefix('BEACH_PROFILE2_')
    elif mode.startswith('BEACH_POLISH1_'):
        sub='beach-polish-v001';mode=mode.removeprefix('BEACH_POLISH1_')
    elif mode.startswith('WATER_POLISH1_'):
        sub='water-polish-v001';mode=mode.removeprefix('WATER_POLISH1_')
    elif mode.startswith('WATER_ARCH_'):
        sub='water-arch-v001';mode=mode.removeprefix('WATER_ARCH_')
    elif mode.startswith('LAGOON_WATER1_'):
        sub='lagoon-water-v001';mode=mode.removeprefix('LAGOON_WATER1_')
    elif mode.startswith('LAGOON_SHORE1_'):
        sub='lagoon-shore-v001';mode=mode.removeprefix('LAGOON_SHORE1_')
    elif mode.startswith('LAGOON_BEAUTY1_'):
        sub='lagoon-beauty-v001';mode=mode.removeprefix('LAGOON_BEAUTY1_')
    elif mode.startswith('LAGOON_LIGHT1_'):
        sub='lagoon-light-v001';mode=mode.removeprefix('LAGOON_LIGHT1_')
    elif mode.startswith('ROOT_CONTACT1_'):
        sub='root-native-v001';mode=mode.removeprefix('ROOT_CONTACT1_')
    elif mode.startswith('GROUND_DRESSING1_'):
        sub='ground-dressing-v001';mode=mode.removeprefix('GROUND_DRESSING1_')
    elif mode.startswith('ARRIVAL_CAMP1_'):
        sub='arrival-camp-v001';mode=mode.removeprefix('ARRIVAL_CAMP1_')
    elif mode.startswith('COVE_DELIVERY1_'):
        sub='playable-delivery-v001';mode=mode.removeprefix('COVE_DELIVERY1_')
    elif mode.startswith('COVE_INTEGRATION1_'):
        sub='cove-integration-v001';mode=mode.removeprefix('COVE_INTEGRATION1_')
    elif mode.startswith('LIMESTONE1_'):
        sub='limestone-v001';mode=mode.removeprefix('LIMESTONE1_')
    elif mode.startswith('SHORE_BLOCKS2_'):
        sub='shore-blocks-v002';mode=mode.removeprefix('SHORE_BLOCKS2_')
    elif mode.startswith('SHORE_BLOCKS_'):
        sub='shore-blocks-v001';mode=mode.removeprefix('SHORE_BLOCKS_')
    elif mode.startswith('CLIFF_PANEL6_'):
        sub='cliff-panel-v006';mode=mode.removeprefix('CLIFF_PANEL6_')
    elif mode.startswith('CLIFF_TOPOLOGY4_'):
        sub='cliff-topology-v004';mode=mode.removeprefix('CLIFF_TOPOLOGY4_')
    elif mode.startswith('CLIFF_TOPOLOGY5_'):
        sub='cliff-topology-v005';mode=mode.removeprefix('CLIFF_TOPOLOGY5_')
    elif mode.startswith('CLIFF_TOPOLOGY6_'):
        sub='cliff-topology-v006';mode=mode.removeprefix('CLIFF_TOPOLOGY6_')
    elif mode.startswith('CLIFF_TOPOLOGY7_'):
        sub='cliff-topology-v007';mode=mode.removeprefix('CLIFF_TOPOLOGY7_')
    elif mode.startswith('CLIFF_TOPOLOGY8_'):
        sub='cliff-topology-v008';mode=mode.removeprefix('CLIFF_TOPOLOGY8_')
    elif mode.startswith('CLIFF_TOPOLOGY9_'):
        sub='cliff-topology-v009';mode=mode.removeprefix('CLIFF_TOPOLOGY9_')
    elif mode.startswith('CLIFF_TOPOLOGY10_'):
        sub='cliff-topology-v010';mode=mode.removeprefix('CLIFF_TOPOLOGY10_')
    elif mode.startswith('CLIFF_TOPOLOGY11_'):
        sub='cliff-topology-v011';mode=mode.removeprefix('CLIFF_TOPOLOGY11_')
    elif mode.startswith('SHORE_FOOT4_'):
        sub='shore-foot-v004';mode=mode.removeprefix('SHORE_FOOT4_')
    elif mode.startswith('SHORE_FOOT3_'):
        sub='shore-foot-v003';mode=mode.removeprefix('SHORE_FOOT3_')
    elif mode.startswith('SHORE_FOOT2_'):
        sub='shore-foot-v002';mode=mode.removeprefix('SHORE_FOOT2_')
    elif mode.startswith('SHORE_FOOT_'):
        sub='shore-foot-v001';mode=mode.removeprefix('SHORE_FOOT_')
    elif mode.startswith('ART70_REVIEW_'):
        sub='native-art70-review-v001';mode=mode.removeprefix('ART70_REVIEW_')
    elif mode.startswith('CONTINUOUS69_'):
        sub='cliff-cage-v070';mode=mode.removeprefix('CONTINUOUS69_')
    elif mode.startswith('CONTINUOUS67_'):
        sub='cliff-cage-v068';mode=mode.removeprefix('CONTINUOUS67_')
    elif mode.startswith('CAGE63_'):
        sub='cliff-cage-v063';mode=mode.removeprefix('CAGE63_')
    elif mode.startswith('CAGE61_'):
        sub='cliff-cage-v061';mode=mode.removeprefix('CAGE61_')
    elif mode.startswith('CAGE59_'):
        sub='cliff-cage-v059';mode=mode.removeprefix('CAGE59_')
    elif mode.startswith('CAGE57_'):
        sub='cliff-cage-v057';mode=mode.removeprefix('CAGE57_')
    elif mode.startswith('CAGE53_'):
        sub='cliff-cage-v053';mode=mode.removeprefix('CAGE53_')
    elif mode.startswith('CAGE51_'):
        sub='cliff-cage-v051';mode=mode.removeprefix('CAGE51_')
    elif mode.startswith('CAGE49_'):
        sub='cliff-cage-v049';mode=mode.removeprefix('CAGE49_')
    elif mode.startswith('CAGE47_'):
        sub='cliff-cage-v047';mode=mode.removeprefix('CAGE47_')
    elif mode.startswith('CAGE45_'):
        sub='cliff-cage-v045';mode=mode.removeprefix('CAGE45_')
    elif mode.startswith('CAGE43_'):
        sub='cliff-cage-v043';mode=mode.removeprefix('CAGE43_')
    if mode.startswith('CAGE39_'):
        sub='cliff-cage-v039';mode=mode.removeprefix('CAGE39_')
    if mode.startswith('CAGE38_'):
        sub='cliff-cage-v038';mode=mode.removeprefix('CAGE38_')
    if mode.startswith('CAGE37_'):
        sub='cliff-cage-v037';mode=mode.removeprefix('CAGE37_')
    if mode.startswith('CAGE36_'):
        sub='cliff-cage-v036';mode=mode.removeprefix('CAGE36_')
    if mode.startswith('CAGE35_'):
        sub='cliff-cage-v035';mode=mode.removeprefix('CAGE35_')
    if mode.startswith('CAGE34_'):
        sub='cliff-cage-v034';mode=mode.removeprefix('CAGE34_')
    if mode.startswith('CAGE33_'):
        sub='cliff-cage-v033';mode=mode.removeprefix('CAGE33_')
    if mode.startswith('CAGE32_'):
        sub='cliff-cage-v032';mode=mode.removeprefix('CAGE32_')
    if mode.startswith('CAGE31_'):
        sub='cliff-cage-v031';mode=mode.removeprefix('CAGE31_')
    if mode.startswith('CAGE30_'):
        sub='cliff-cage-v030';mode=mode.removeprefix('CAGE30_')
    if mode.startswith('CAGE29_'):
        sub='cliff-cage-v029';mode=mode.removeprefix('CAGE29_')
    if mode.startswith('CAGE28_'):
        sub='cliff-cage-v028';mode=mode.removeprefix('CAGE28_')
    if mode.startswith('CAGE26_'):
        sub='cliff-cage-v026';mode=mode.removeprefix('CAGE26_')
    if mode.startswith('CAGE25_'):
        sub='cliff-cage-v025';mode=mode.removeprefix('CAGE25_')
    if mode.startswith('CAGE24_'):
        sub='cliff-cage-v024';mode=mode.removeprefix('CAGE24_')
    if mode.startswith('CAGE7_'):
        sub='cliff-cage-v007';mode=mode.removeprefix('CAGE7_')
    if mode.startswith('CAGE5_'):
        sub='cliff-cage-v005';mode=mode.removeprefix('CAGE5_')
    if mode.startswith('RELIEF15_'):
        sub='cliff-relief-v015';mode=mode.removeprefix('RELIEF15_')
    if mode.startswith('RELIEF14_'):
        sub='cliff-relief-v014';mode=mode.removeprefix('RELIEF14_')
    if mode.startswith('RELIEF12_'):
        sub='cliff-relief-v012';mode=mode.removeprefix('RELIEF12_')
    if mode.startswith('RELIEF11_'):
        sub='cliff-relief-v011';mode=mode.removeprefix('RELIEF11_')
    if mode.startswith('RELIEF10_'):
        sub='cliff-relief-v010';mode=mode.removeprefix('RELIEF10_')
    if mode.startswith('RELIEF9_'):
        sub='cliff-relief-v009';mode=mode.removeprefix('RELIEF9_')
    if mode.startswith('RELIEF8_'):
        sub='cliff-relief-v008';mode=mode.removeprefix('RELIEF8_')
    if mode.startswith('RELIEF7_'):
        sub='cliff-relief-v007';mode=mode.removeprefix('RELIEF7_')
    if mode.startswith('RELIEF6_'):
        sub='cliff-relief-v006';mode=mode.removeprefix('RELIEF6_')
    if mode.startswith('RELIEF5_'):
        sub='cliff-relief-v005';mode=mode.removeprefix('RELIEF5_')
    if mode.startswith('RELIEF4_'):
        sub='cliff-relief-v004';mode=mode.removeprefix('RELIEF4_')
    if mode.startswith('RELIEF3_'):
        sub='cliff-relief-v003';mode=mode.removeprefix('RELIEF3_')
    if mode.startswith('RELIEF2_'):
        sub='cliff-relief-v002';mode=mode.removeprefix('RELIEF2_')
    if mode.startswith('RELIEF_'):
        sub='cliff-relief-v001';mode=mode.removeprefix('RELIEF_')
    if mode.startswith('INTEGRATE35_'):
        sub='massing-v035';mode=mode.removeprefix('INTEGRATE35_')
    if mode.startswith('SHORE_COVE2_'):
        sub='shoreline-cove-v002';mode=mode.removeprefix('SHORE_COVE2_')
    if mode.startswith('SHORE_COVE_'):
        sub='shoreline-cove-v001';mode=mode.removeprefix('SHORE_COVE_')
    if mode.startswith('GROUND_SHAPE_'):
        sub='ground-feather-v003';mode=mode.removeprefix('GROUND_SHAPE_')
    if mode.startswith('INTEGRATE34_'):
        sub='massing-v034';mode=mode.removeprefix('INTEGRATE34_')
    if mode.startswith('SHAPE_DEPTH_'):
        sub='lagoon-shape-depth-v001';mode=mode.removeprefix('SHAPE_DEPTH_')
    if mode.startswith('SHAPE2_'):
        sub='lagoon-shape-v002';mode=mode.removeprefix('SHAPE2_')
    if mode.startswith('BUTTRESS_'):
        sub='lagoon-buttress-v001';mode=mode.removeprefix('BUTTRESS_')
    if mode.startswith('LAGOON_COMP2_'):
        sub='lagoon-composition-v002';mode=mode.removeprefix('LAGOON_COMP2_')
    if mode.startswith('INTEGRATE33_'):
        sub='massing-v033';mode=mode.removeprefix('INTEGRATE33_')
    if mode.startswith('INNER_FACE3_'):
        sub='inner-face-v003';mode=mode.removeprefix('INNER_FACE3_')
    if mode.startswith('INNER_FACE2_'):
        sub='inner-face-v002';mode=mode.removeprefix('INNER_FACE2_')
    if mode.startswith('INNER_FACE_'):
        sub='inner-face-v001';mode=mode.removeprefix('INNER_FACE_')
    if mode.startswith('INTEGRATE32_'):
        sub='massing-v032';mode=mode.removeprefix('INTEGRATE32_')
    if mode.startswith('SHORE_TRANSITION_'):
        sub='shore-transition-v001';mode=mode.removeprefix('SHORE_TRANSITION_')
    if mode.startswith('SHORE_DEPTH_'):
        sub='shore-depth-v001';mode=mode.removeprefix('SHORE_DEPTH_')
    if mode.startswith('SHORE_CAP_'):
        sub='shore-cap-v002';mode=mode.removeprefix('SHORE_CAP_')
    if mode.startswith('INTEGRATE31_'):
        sub='massing-v031';mode=mode.removeprefix('INTEGRATE31_')
    if mode.startswith('SHORE_CONTACT_'):
        sub='shore-contact-v001';mode=mode.removeprefix('SHORE_CONTACT_')
    if mode.startswith('ROCKY_SHORE_'):
        sub='beach-profile-v001';mode=mode.removeprefix('ROCKY_SHORE_')
    for prefix,revision in [('FOOT_','cliff-foot-v001'),('INNER_','lagoon-wall-v003'),('INTEGRATE30_','massing-v030'),('RIM_QUALIFY_','rim-v025'),('RIM_BOUNDARY_','ground-feather-v002'),('RIM_OUTER_','rim-v024'),('INTEGRATE29_','massing-v029'),('RIM_LITE_','rim-v020'),('RIM_CAP_','rim-v018'),('RIM_FORM_','rim-v013'),('RIM_','rim-v008'),('HERO_','hero-wall-v014'),('INTEGRATE_','massing-v028')]:
        if mode.startswith(prefix):sub=revision;mode=mode[len(prefix):];break
    if mode.startswith('SHORE_DETAIL_'):
        sub='shore-detail-v001';mode=mode.removeprefix('SHORE_DETAIL_')
    if mode.startswith('WATER_BOUNDARY_'):
        sub='water-boundary-v001';mode=mode.removeprefix('WATER_BOUNDARY_')
    path=N.ROOT/'artifacts/islands/island_02'/sub/'native-pilot.py'
    spec=i.spec_from_file_location('_rock_patch',path);m=i.module_from_spec(spec);spec.loader.exec_module(m)
    return m.main(N,mode,run_id)
