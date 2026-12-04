# 1D Vertical List (V-List) Layout Specification & Test Matrix

**Catalog:** [`TEST_CATALOG.md`](TEST_CATALOG.md) — master index (all layout types, UT files, manual checklists).  
**Manual QA:** [`example/screens/comparison/VLIST_MANUAL_TESTS.md`](../../example/screens/comparison/VLIST_MANUAL_TESTS.md) (in-app copy: `VListManualTestsContent.ts`).

Master spec for `rncv::ListLayout`. Each row maps to a gtest in `ListLayoutTest.cpp` when **Implemented = Yes**. Rows marked **No** are intentionally deferred (backlog, other layout types, or not yet built).

**Legend — Implemented**
- **Yes** — enforced by a passing unit test against current engine behavior
- **Partial** — covered by a weaker or adjacent test; full assertion not automated
- **No** — not tested; see **Why not**

**Separator + itemSpacing rule:** when both are non-zero, layout order is **item → separator → itemSpacing** (UIKit-style: separator sits flush under the cell; `itemSpacing` is additional gap before the next cell). RN `ItemSeparatorComponent` + list gap follow the same stacking.

## Master Test Matrix

| Cat | ID | Test Case | Scenario / Input | Mathematical Assertion | GTest | Impl | Why not |
|:---|:---|:---|:---|:---|:---|:---|:---|
| 1 | 1.1 | Single Item | 1 item, h=100 | y=0, bottom=100, contentH=100 | `Cat1_SingleItem` | Yes | — |
| 1 | 1.2 | Uniform Array | 10k items, h=50, gap=10 | ∀i: top[i]=bottom[i-1]+gap; contentH=599990 | `Cat1_UniformChainInvariant` | Yes | — |
| 1 | 1.3 | Variable Array | 1k random positive heights | no overlaps; bottom=top+height | `Cat1_3_VariableHeightFuzz` | Yes | Seeded `std::mt19937(42)` |
| 1 | 1.4 | Float Accumulation | 10k × 33.333… | full chain + last Y via epsilon | `Cat1_FloatingPointAccumulationGuard` | Yes | — |
| 1 | 1.5 | Giant Dataset | 1M uniform items | no overflow / crash; spot-check last Y | `Cat1_5_GiantDatasetSmoke` | Yes | Smoke only (last index + contentH) |
| 2 | 2.1 | Empty State | itemCount=0 | contentH=0; query [-1,-1] | `Cat2_EmptyDataset`, `Cat4_EmptyCache` | Yes | — |
| 2 | 2.2 | Pure Zero-Height | 100 items, h=0 | all Y=0; query returns all | `Cat2_PureZeroHeightItems` | Yes | — |
| 2 | 2.3 | Sparse Zero-Height | [50,0,50] + gap | zero item consumes gap | `Cat2_ZeroHeightItems`, `Cat3_ZeroHeightWithGaps` | Yes | — |
| 2 | 2.4 | Negative Heights | h=-20 in itemHeights | clamp to 0; Y never shrinks | `Cat2_NegativeHeightGuard`, `Cat6_NegativeYogaMeasurements` | Yes | — |
| 2 | 2.5 | Giant Cells | h=50,000 | bounds + spatial query OK | `Cat2_GiantCell` | Yes | — |
| 3 | 3.1 | Item Spacing | 10×100, gap=10 | item[1].top=110; contentH=1090 | `YPositions_WithSpacing`, `Cat1_UniformHeightAccumulation` | Yes | — |
| 3 | 3.2 | Gap + Zero Height | [50,0,50], gap=10 | item[2].top=70 (0-height consumes gap) | `Cat3_ZeroHeightWithGaps` | Yes | Resolved: gap applies after 0-height item |
| 3 | 3.3 | Content Insets | insetTop=20, insetBottom=30 | item[0].y=20; contentH=lastBottom+30 | `Cat3_SectionInsetsAndItemSpacing` | Yes | Via `setContentExtent` |
| 3 | 3.4 | Insets + Empty List | 0 items, insets 20+30 | contentH=50 | `Cat3_InsetsWithEmptyList` | Yes | Via `setContentExtent` |
| 3 | 3.5 | Cross-Axis Geometry | viewport=390, insets L10 R20 | x=10, width=360 | `Cat3_CrossAxisGeometry`, `Cat13_VListItemFullWidthFrame` | Yes | — |
| 3 | 3.6 | Separator + Spacing | sep h=10, gap=8, items h=100 | item[1].top=118; contentH=218 | `Cat3_SeparatorThenItemSpacing` | Yes | item → sep → spacing |
| 4 | 4.1 | Exact Match | 11×100, VP [200,300] | flat range [2,2] | `Cat4_ExactMatch` | Yes | — |
| 4 | 4.2 | Partial Intersection | VP [150,350] | flat range [1,3] | `Cat4_PartialIntersection` | Yes | — |
| 4 | 4.3 | Overscroll Top | VP [-500,-100] | firstIdx=0 (clamp, not empty) | `Cat4_OverscrollBounds` | Yes | Engine clamps to first item |
| 4 | 4.4 | Overscroll Bottom | VP past content | lastIdx=N-1 | `Cat4_OverscrollBounds` | Yes | — |
| 4 | 4.5 | Giant Intersect | item h=1000, VP [100,500] | [0,0] | `Cat4_GiantIntersect` | Yes | — |
| 4 | 4.6 | Zero-Height Viewport | VP [150,150], h=100 | flat index 1 (item at [100,200)) | `Cat4_findRangeByPrimary_ZeroHeightViewport` | Yes | Point query uses closed interval |
| 4 | 4.7 | Empty Cache Query | 0 items, VP [0,800] | [-1,-1] | `Cat4_EmptyCache` | Yes | — |
| 5 | 5.1 | Single Append | append at N | frames 0..N-1 unchanged; item N new | `Cat5_SingleAppend` | Yes | — |
| 5 | 5.2 | Single Prepend | prepend at 0 | survivors shift by new height | `Cat5_SinglePrepend` | Yes | — |
| 5 | 5.3 | Mid-List Delete | delete index 500/1000 | shift + contentH | `Cat5_MidListDelete` | Yes | — |
| 5 | 5.4 | Mid-List Resize | item 500: 100→250 | below unchanged; above +150 | `Cat5_MidListResize`, `ApplyMeasurements_*` | Yes | — |
| 5 | 5.5 | Batch Clear | N→0 items | empty cache, contentH=0 | `Cat5_BatchClear` | Yes | — |
| 5 | 5.6 | Mid-List Insert | insert at 1 | stash restores measured heights | `Cat5_MidListInsert` | Yes | — |
| 5 | 5.7 | Complex Batch Mutation | delete+reorder+insert | identity-key stash | `Cat5_ComplexBatchMutation` | Yes | — |
| 5 | 5.8 | Ghost Gap on Delete First | delete index 0 | new first snaps to insetTop | `Cat5_DeleteFirstItem_RemovesGhostGap` | Yes | — |
| 5 | 5.9 | Gap Preservation on Delete | delete middle | one gap between survivors | `Cat5_GapPreservationOnDelete` | Yes | — |
| 5 | 5.10 | Total Replacement | swap key sets | old stash discarded | `Cat5_TotalReplacement_Swap` | Yes | — |
| 6 | 6.1 | Cache Initialization | est=50, 100 items | Y prefilled; contentH=5000 | `Cat6_CacheInitialization` | Yes | — |
| 6 | 6.2 | Cache Override | item 10 → 120px | items 11+ shift +70 | `Cat6_CacheOverride` | Yes | — |
| 6 | 6.3 | Estimation Shift | est 50→75 | measured kept; rest use 75 | `Cat6_EstimationShift` | Yes | — |
| 6 | 6.4 | Zero-Height Estimate | est=0 | stack at Y=0; expand on measure | `Cat6_ZeroHeightEstimationFallback` | Yes | — |
| 6 | 6.5 | Asymmetric Height Arrays | count=100, heights len=10 | fallback to scalar | `Cat6_AsymmetricEstimationArrays` | Yes | — |
| 6 | 6.6 | Negative Yoga Measurements | delta h=-50 | clamp 0 | `Cat6_NegativeYogaMeasurements` | Yes | — |
| 7 | 7.1 | NaN / Infinity Heights | NaN or ∞ measure | finite cache | `Cat7_NaN_ItemHeight`, `Cat7_InfinityItemHeight` | Yes | — |
| 7 | 7.2 | NaN Spacing / Insets | NaN spacing/insetTop | finite Y positions | `Cat7_NaN_SpacingAndInsets` | Yes | — |
| 7 | 7.3 | Empty String Keys | keys=["","",""] | fallback to positional keys | `Cat7_EmptyStringCacheKeys` | Yes | — |
| 7 | 7.4 | Separators vs Gaps | gap=0, separator h=10 | item[1].top=item[0].bottom+10; no trailing sep | `Cat7_SeparatorsVsGaps`, `Cat10_ItemSeparators` | Yes | gap=0: separator only |
| 7 | 7.5 | 64-bit Content Overflow | 50k × 100k px | contentH > 2³¹ | `Cat7_DoublePrecision_NoOverflow` | Yes | — |
| 7 | 7.6 | Sub-pixel Rounding | 3 × 33.333… | contentH=100 exact | `Cat7_SubPixelRounding` | Yes | — |
| 8 | 8.1 | Fixed-Height Window | VP 1000, stride 100 | visible/render with +1 overscan | `Cat8_WindowController_FixedRanges` | Yes | WindowController adds ±1 buffer |
| 8 | 8.2 | Variable-Height Window | positions [0,100,150,350,450] | visible [1,3] | `Cat8_WindowController_VariableRanges` | Yes | — |
| 8 | 8.3 | Bidirectional Prepend MVC | prepend while scrolled | correction locks anchor | `Cat8_BidirectionalPrepend` | Yes | — |
| 8 | 8.4 | Velocity Expansion | velocity ±4 | asymmetric render pad | `Cat8_VelocityExpansion` | Yes | — |
| 8 | 8.5 | Budget Constraints | 5-VP budget | visible preserved | `Cat8_ApplyBudget` | Yes | — |
| 8 | 8.7 | Maintain Visible Content | expand above viewport | scroll correction pins anchor | `Cat8_MaintainVisibleContent_Expansion` | Yes | — |
| 9 | 9.1 | Header/Footer Flow | hdr 50, 2×100, ftr 30 | contentH=280 | `Cat9_SectionHeaderFooterFlow` | Yes | — |
| 9 | 9.2 | Empty Section | hdr 50, 0 items, ftr 30 | contentH=80 | `Cat9_EmptySectionHeaderFooter` | Yes | — |
| 9 | 9.3 | Supplementary Flags | header/footer emitted | isSupplementary + kind | `Cat9_SupplementaryCacheFlags` | Yes | — |
| 9 | 9.4 | Zero-Height Suppression | hdr/ftr h=0 | no phantom attrs | `Cat9_ZeroHeightSuppression` | Yes | — |
| 9 | 9.5 | Item-Attached Badges | badge on item | badge Y follows item | — | No | Feature backlog |
| 10 | 10.1 | Section Background Union | bg spans hdr→ftr | bg.y=hdr.y; bg.h=section | `Cat10_SectionBackgroundUnion` | Yes | — |
| 10 | 10.2 | Decorative Resizing | item grows | bg grows with section | `Cat10_DecorativeResizing` | Yes | — |
| 10 | 10.3 | Item Separators | emitSeparators | separator between items only | `Cat10_ItemSeparators` | Yes | — |
| 10 | 10.4 | Cross-Section Dividers | divider between sections | spans footer→next header | — | No | Feature backlog |
| 11 | 11.1 | RTL Section Inset Swap | isRTL, insets L10 R30 | x=30, width=360 | — | No | `isRTL` not in ListLayoutParams |
| 11 | 11.2 | RTL Separator Insets | isRTL + separators | trailing inset maps to visual left | — | No | RTL not implemented |
| 11 | 11.3 | RTL Section Background | isRTL + bg insets | mirrored x | — | No | RTL not implemented |
| 11 | 11.4 | RTL Supplementary | pinned RTL header text | align right | — | No | Not for v-list |
| 11 | 11.5 | TTB Constraint Swap | vertical writing mode | cross-axis overflow | — | No | Not for v-list |
| 11 | — | LTR baseline insets | LTR insets (pre-RTL) | x=left inset | `Cat11_LTRSectionInsets`, `Cat11_LTRSeparatorInsets`, `Cat11_LTRSectionBackgroundInsets` | Yes | LTR regression until RTL lands |
| 12 | 12.1 | Section Insets vs Margins | insetTop/Bottom + gap | section primary height | `Cat12_SectionInsetsVsMargins` | Yes | — |
| 12 | 12.2 | Inter-Section Spacing | sectionSpacing=50 | sec1 header Y correct | `Cat12_InterSectionSpacing` | Yes | — |
| 12 | 12.3 | Multi-Section Spatial Query | VP spans gap | flat range crosses sections | `Cat12_MultiSectionSpatialQuery` | Yes | Requires per-section flatIndexBase |
| 12 | 12.4 | Z-Index Invariants | bg/items/sep/hdr | bg z=-1 | `Cat12_ZIndexCacheDepthInvariants` | Yes | — |
| 12 | 12.5 | Zero-Item Section Flow | empty sec + spacing | next section Y | `Cat12_ZeroItemSectionInsetAndSpacing` | Yes | — |
| 12 | 12.6 | Multi-Section Measure Cascade | sec0 item grows | sec1 + sec0 footer shift | `Cat12_MultiSectionMeasurementCascade` | Yes | — |
| 13 | 13.1 | V-List Full-Width Items | insets L10 R30 | all items x/width | `Cat13_VListItemFullWidthFrame` | Yes | — |
| 13 | 13.2 | V-List Full-Width Supplementary | hdr/ftr insets | full cross width | `Cat13_VListSupplementaryFullWidthFrame` | Yes | — |
| 13 | 13.3 | H-List Cross-Stretch | H-list stretch | — | — | No | Not for v-list |
| 13 | 13.4 | H-List Cross-Center | H-list center | — | — | No | Not for v-list |
| 13 | 13.5 | H-List Max Intrinsic | H-list auto height | — | — | No | Not for v-list |
| 13 | 13.6 | V-List Variable Widths | item wider than list | clamp/hidden | — | No | Not for v-list (Yoga owns width) |
| 14–17 | — | Grid / Flow layouts | various | — | — | No | Not for v-list — see GridLayoutTest |
| 18 | 18.1 | Scroll To Index Top | item 50, VP 1000 | target=item.top | `Cat18_ScrollToIndex_Top` | Yes | Via `ScrollAlignment.cpp` |
| 18 | 18.2 | Scroll Center | align=center | centered offset | `Cat18_ScrollToIndex_Center` | Yes | — |
| 18 | 18.3 | Scroll Bottom | align=bottom | bottom aligned | `Cat18_ScrollToIndex_Bottom` | Yes | — |
| 18 | 18.4 | Scroll Nearest | already visible | no delta | `Cat18_ScrollToIndex_Nearest` | Yes | — |
| 18 | 18.5 | Far-End Estimated Jump | item 9000, est=50 | Y=450000 + scroll target | `Cat18_FarEndEstimatedJump` | Yes | Layout + scroll math |
| 18 | 18.6 | Out-of-Bounds Clamping | index past end | clamp to max scroll | `Cat18_OutOfBoundsTargetClamping` | Yes | — |
| 18 | 18.7 | Header Offset Alignment | sec1 item 0 + header | target=header.top | `Cat18_HeaderOffsetScrollAlignment` | Yes | Scroll to header key |
| 19 | 19.1 | invalidateFrom | from item-0-2, est=150 | items 0–1 untouched | `Cat19_InvalidateFrom_ItemKey` | Yes | Uses params estimate on reflow |
| 19 | 19.2 | invalidateSectionsFrom | from section 1 | sec0 untouched | `Cat19_InvalidateSectionsFrom` | Yes | — |
| 19 | 19.3 | Background Vertical Insets | bg insets 10/20 | shrunk bg frame | `Cat19_SectionBackgroundVerticalInsets` | Yes | — |
| 19 | 19.4 | Flat Index Mapping | hdr/item/ftr flatIdx | explicit flatIndex fields | `Cat19_FlatIndexRangeMapping` | Yes | — |
| 20 | 20.1 | Fresh/Cache Path Parity | identical inputs | identical Y | `FreshAndCacheParity_UniformHeight` | Yes | Infra — not in original matrix |
| 20 | 20.2 | Stash Fallback Chain | stash→clear→recompute | measured heights restored | `StashFallback_*`, `FallbackChain_*` | Yes | Infra |
| 20 | 20.3 | Insert/Delete Shifts | mid insert identity keys | items before unchanged | `InsertInMiddle_ItemsBeforeUnchanged` | Yes | — |
| 20 | 20.4 | Trailing Gap Suppression | N items, gap G | no gap after last item | `Cat1_UniformHeightAccumulation` | Yes | Implicit in contentH math |
| 20 | 20.5 | Sticky Header Index Path | leadPin on item-1-0 | target=header.top | `Cat20_5_LeadPinSectionHeader` | Yes | `item-{s}-{i}` → `item-{s}-header` |
| 21 | 21.1 | Chat Prepend + Variable Heights | prepend batch, mixed measured h | MVC correction pins anchor | — | No | Feature backlog — Cat8 uses uniform heights |
| 21 | 21.2 | Chat Prepend Post-Yoga | snapshot → prepare → measure → correct | correction uses measured h, not est | `ListLayoutIntegration.PostYogaPrepend_*` | Yes | `ListLayoutIntegrationTest.cpp` |
| 21 | 21.3 | Bottom-Pinned Append | user at max scroll, append message | stays at bottom (scroll policy) | — | No | Feature backlog — not layout; scrollToEnd / contentOffset |
| 21 | 21.4 | Reverse Pagination Prefetch | scroll up near top | prefetch keys above viewport | — | No | Feature backlog — JS `onPrefetch`; no inverted-window UT |
| 21 | 21.5 | Inverted / Upside-Down List | `inverted` or scaleY flip | anchor + MVC in reversed coords | — | No | Feature backlog — no `inverted` in CollectionView yet |
| 21 | 21.6 | Bidirectional Infinite Scroll | prepend history + append live | MVC + size correction coexist | — | No | Feature backlog — REQUIREMENTS §5 open design |

## Feature backlog (chat / reversed list)

Category **21** rows are **spec placeholders only** — no gtests until product picks an inverted-list strategy and wires scroll + MVC. Related layout/MVC behavior that *is* tested today:

- **Prepend layout** — Cat 5.2, 5.6, 20.3; **prepend MVC (uniform)** — Cat 8.3, 8.7; `MVCCorrectionTest.cpp`
- **Append layout** — Cat 5.1

Cat 21 covers what a full chat UX still needs beyond that.

## Manual QA (example app)

See **[`example/screens/comparison/VLIST_MANUAL_TESTS.md`](../../example/screens/comparison/VLIST_MANUAL_TESTS.md)** — opened from **Riff Demo → List ↕ → ? Tests**.  
In-app string: **`example/screens/comparison/VListManualTestsContent.ts`** (copy manually from the MD file).

## V-list gaps still worth adding (not yet in matrix)

1. **Horizontal ListLayout** — `horizontal=true` path exists in engine but is out of v-list scope here.
2. **scrollToIndexPath JSI integration test** — Cat18 + `ScrollAlignment.cpp` shared with `doScrollToKey`; no end-to-end TurboModule test yet.
3. **Nightly 1M full-chain loop** — 1.5 smoke only checks last index + contentH.

## Running tests

From `packages/rn-collection-view`:

```bash
yarn test:cpp:vlist   # ListLayout.* + ListLayoutIntegration.* + MVCCorrection.*
yarn test:cpp:quick   # rebuild + same filter
```

Or directly:

```bash
cd packages/rn-collection-view/cpp/tests
cmake -B build -S . && cmake --build build
./build/rncv_tests --gtest_filter='ListLayout.*:ListLayoutIntegration.*:MVCCorrection.*'
```
