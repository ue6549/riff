/**
 * ListLayoutTest.cpp — Unit tests for ListLayout calculation paths.
 *
 * Case matrix (all scenarios, GTest names, impl status):
 *   cpp/tests/LIST_LAYOUT_SPEC.md
 *
 * Master catalog (UT + manual + commands):
 *   cpp/tests/TEST_CATALOG.md
 *
 * Manual QA (Fabric / Yoga / scroll — not covered here):
 *   example/screens/comparison/VLIST_MANUAL_TESTS.md
 *   (in-app: example/screens/comparison/VListManualTestsContent.ts)
 *
 * Verifies:
 *   1. computeSection (fresh path) and computeSectionFromCache (stash path)
 *      produce identical Y positions for identical inputs.
 *   2. stash fallback chain: cache hit → stash hit → itemHeights[i] → scalar.
 *   3. Insert/delete position correctness.
 *   4. applyMeasurements cascade correctness.
 */

#include <gtest/gtest.h>
#include <limits>
#include <random>
#include "LayoutCache.h"
#include "ScrollAlignment.h"
#include "layouts/ListLayout.h"
#include "WindowController.h"


using namespace rncv;

// ─── Helpers ──────────────────────────────────────────────────────────────────

/// Build a minimal single-section ListLayoutParams.
static ListLayoutParams makeParams(int itemCount, double itemHeight = 56.0,
                                    double spacing = 0.0, double viewport = 390.0) {
  ListLayoutParams p;
  p.itemCount    = itemCount;
  p.itemHeight   = itemHeight;
  p.itemSpacing  = spacing;
  p.viewportWidth = viewport;
  return p;
}

/// Build params with per-item heights array.
static ListLayoutParams makeParamsWithHeights(const std::vector<double>& heights,
                                               double spacing = 0.0) {
  ListLayoutParams p;
  p.itemCount   = static_cast<int>(heights.size());
  p.itemHeight  = heights.empty() ? 44.0 : heights[0]; // scalar fallback
  p.itemHeights = heights;
  p.itemSpacing = spacing;
  p.viewportWidth = 390.0;
  return p;
}

/// Read item Y from cache by default key "item-{section}-{index}".
static double getY(LayoutCache& cache, int section, int index) {
  const std::string key = "item-" + std::to_string(section) + "-" + std::to_string(index);
  auto attrs = cache.getAttributes(key);
  return attrs ? attrs->frame.y : -1.0;
}

static double getH(LayoutCache& cache, int section, int index) {
  const std::string key = "item-" + std::to_string(section) + "-" + std::to_string(index);
  auto attrs = cache.getAttributes(key);
  return attrs ? attrs->frame.height : -1.0;
}

// ─── Fresh path vs. cache path parity ────────────────────────────────────────

TEST(ListLayout, FreshAndCacheParity_UniformHeight) {
  // Two caches, two layout objects — produce identical Y positions.
  auto cache1 = std::make_shared<LayoutCache>();
  auto cache2 = std::make_shared<LayoutCache>();
  ListLayout layout1(cache1);
  ListLayout layout2(cache2);

  auto p = makeParams(5, 56.0);

  // Run computeSections (uses computeSectionFromCache internally now).
  layout1.computeSections({p});

  // Separately populate cache2 by running compute (the old fresh path) is private —
  // so we run computeSections on cache2 as well (it now uses computeSectionFromCache).
  // For parity testing, both should produce the same results since fallback → scalar.
  layout2.computeSections({p});

  for (int i = 0; i < 5; ++i) {
    EXPECT_NEAR(getY(*cache1, 0, i), getY(*cache2, 0, i), 0.1)
      << "Y positions must match at item " << i;
    EXPECT_NEAR(getH(*cache1, 0, i), 56.0, 0.1)
      << "Height must equal itemHeight at item " << i;
  }
}

TEST(ListLayout, YPositions_UniformHeight_NoSpacing) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(5, 56.0)});

  for (int i = 0; i < 5; ++i) {
    EXPECT_NEAR(getY(*cache, 0, i), i * 56.0, 0.1)
      << "Item " << i << " should be at Y=" << (i * 56.0);
  }
}

TEST(ListLayout, YPositions_WithSpacing) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(4, 44.0, 8.0)});
  // item 0: y=0, item 1: y=52, item 2: y=104, item 3: y=156
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 52.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 104.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 3), 156.0, 0.1);
}

TEST(ListLayout, YPositions_PerItemHeights) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<double> heights = {80.0, 40.0, 60.0, 50.0};
  layout.computeSections({makeParamsWithHeights(heights)});

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 80.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 120.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 3), 180.0, 0.1);
}

// ─── Stash fallback chain ─────────────────────────────────────────────────────

TEST(ListLayout, StashFallback_UsesStashedHeight_AfterClear) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Initial layout with measured heights.
  std::vector<double> measuredHeights = {80.0, 60.0, 70.0};
  layout.computeSections({makeParamsWithHeights(measuredHeights)});

  // Mark items as Measured (simulating Yoga measurement).
  for (int i = 0; i < 3; ++i) {
    std::string key = "item-0-" + std::to_string(i);
    auto attrs = cache->getAttributes(key);
    ASSERT_TRUE(attrs.has_value());
    auto updated = *attrs;
    updated.sizingState = SizingState::Measured;
    cache->setAttributes(updated);
  }

  // Stash → clear → recompute (simulates insert/delete flow).
  cache->stashHeights();
  cache->clear();

  // Recompute with scalar estimate (itemHeights empty — as if measuredHeightForItem
  // returned undefined because the cache was cleared).
  auto p = makeParams(3, 44.0); // scalar estimate = 44, stash should win
  layout.computeSections({p});
  cache->clearStash();

  // Stash had measured heights (80, 60, 70) → should be used, not scalar 44.
  EXPECT_NEAR(getH(*cache, 0, 0), 80.0, 0.1) << "Item 0 height should come from stash";
  EXPECT_NEAR(getH(*cache, 0, 1), 60.0, 0.1) << "Item 1 height should come from stash";
  EXPECT_NEAR(getH(*cache, 0, 2), 70.0, 0.1) << "Item 2 height should come from stash";

  // Y positions consistent with stashed heights.
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 80.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 140.0, 0.1);
}

TEST(ListLayout, FallbackChain_ScalarWhenNoStashNoItemHeights) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // No prior layout (empty cache, empty stash), no itemHeights → scalar.
  auto p = makeParams(3, 44.0);
  layout.computeSections({p});

  EXPECT_NEAR(getH(*cache, 0, 0), 44.0, 0.1) << "Scalar estimate should be used as fallback";
  EXPECT_NEAR(getH(*cache, 0, 1), 44.0, 0.1);
  EXPECT_NEAR(getH(*cache, 0, 2), 44.0, 0.1);
}

// ─── Insert/delete position correctness ──────────────────────────────────────

TEST(ListLayout, InsertAtStart_ShiftsSubsequentPositions) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Initial: 5 items at 56px each.
  layout.computeSections({makeParams(5, 56.0)});

  // Record original positions.
  std::vector<double> originalY;
  for (int i = 0; i < 5; ++i) originalY.push_back(getY(*cache, 0, i));

  // Simulate insert 3 items at start: total becomes 8.
  // Stash → clear → recompute 8 items at 56px.
  for (int i = 0; i < 5; ++i) {
    auto attrs = cache->getAttributes("item-0-" + std::to_string(i));
    ASSERT_TRUE(attrs.has_value());
    auto updated = *attrs; updated.sizingState = SizingState::Measured;
    cache->setAttributes(updated);
  }
  cache->stashHeights();
  cache->clear();
  layout.computeSections({makeParams(8, 56.0)});
  cache->clearStash();

  // Items 3..7 (originally 0..4) should have shifted by 3 * 56 = 168.
  for (int i = 0; i < 5; ++i) {
    const double expectedY = originalY[i] + 3 * 56.0;
    EXPECT_NEAR(getY(*cache, 0, i + 3), expectedY, 0.1)
      << "Item " << (i + 3) << " should shift by 3×itemHeight after 3 inserts at start";
  }
  // Items 0..2 are new — should be at 0, 56, 112.
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 56.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 112.0, 0.1);
}

TEST(ListLayout, DeleteAtStart_ShiftsPositionsUp) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(5, 56.0)});

  // Simulate delete 2 items from start: total becomes 3.
  for (int i = 0; i < 5; ++i) {
    auto attrs = cache->getAttributes("item-0-" + std::to_string(i));
    ASSERT_TRUE(attrs.has_value());
    auto updated = *attrs; updated.sizingState = SizingState::Measured;
    cache->setAttributes(updated);
  }
  cache->stashHeights();
  cache->clear();
  layout.computeSections({makeParams(3, 56.0)});
  cache->clearStash();

  // Items 0,1,2 should be at 0, 56, 112 (shifted up by 2×56=112 from original 112, 168, 224).
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 56.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 112.0, 0.1);
}

TEST(ListLayout, InsertInMiddle_ItemsBeforeUnchanged) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<std::string> keys = {"A", "B", "C", "D"};
  auto p1 = makeParams(4, 56.0);
  p1.keys = keys;
  layout.computeSections({p1});

  const double yA = cache->getAttributes("A")->frame.y;
  const double yB = cache->getAttributes("B")->frame.y;
  const double yC = cache->getAttributes("C")->frame.y;
  const double yD = cache->getAttributes("D")->frame.y;

  for (const auto& k : keys) {
    auto mut = *cache->getAttributes(k);
    mut.sizingState = SizingState::Measured;
    cache->setAttributes(mut);
  }
  cache->stashHeights();
  cache->clear();

  // Insert NEW1, NEW2 at index 2 → A, B, NEW1, NEW2, C, D
  std::vector<std::string> keys2 = {"A", "B", "NEW1", "NEW2", "C", "D"};
  auto p2 = makeParams(6, 56.0);
  p2.keys = keys2;
  layout.computeSections({p2});
  cache->clearStash();

  EXPECT_NEAR(cache->getAttributes("A")->frame.y, yA, 0.1) << "Item before insert unchanged";
  EXPECT_NEAR(cache->getAttributes("B")->frame.y, yB, 0.1);
  EXPECT_NEAR(cache->getAttributes("C")->frame.y, yC + 2 * 56.0, 0.1) << "Survivors shift by 2×estimate";
  EXPECT_NEAR(cache->getAttributes("D")->frame.y, yD + 2 * 56.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("NEW1")->frame.y, yB + 56.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("NEW2")->frame.y, yB + 2 * 56.0, 0.1);
}

// ─── applyMeasurements cascade ────────────────────────────────────────────────

TEST(ListLayout, ApplyMeasurements_SingleDelta_ShiftsItemsBelow) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // 5 items at 56px each: Y = 0, 56, 112, 168, 224.
  layout.computeSections({makeParams(5, 56.0)});

  // Simulate Yoga measuring item-0-1 as 100 instead of 56.
  MeasurementDelta delta;
  delta.key      = "item-0-1";
  delta.index    = 1;
  delta.oldValue = 56.0;
  delta.newValue = 100.0;

  const bool handled = layout.applyMeasurements({delta}, *cache);
  EXPECT_TRUE(handled) << "ListLayout must handle applyMeasurements";

  // Item 1: height = 100, Y = 56 (unchanged).
  EXPECT_NEAR(getH(*cache, 0, 1), 100.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 56.0, 0.1);

  // Items 2,3,4 shift by +44 (100-56).
  EXPECT_NEAR(getY(*cache, 0, 2), 156.0, 0.1);  // was 112, now 112+44=156
  EXPECT_NEAR(getY(*cache, 0, 3), 212.0, 0.1);  // was 168, now 168+44=212
  EXPECT_NEAR(getY(*cache, 0, 4), 268.0, 0.1);  // was 224, now 224+44=268

  // Item 0: before the delta — unchanged.
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getH(*cache, 0, 0), 56.0, 0.1);
}

TEST(ListLayout, ApplyMeasurements_MultipleDeltas_AggregateShift) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(5, 56.0)});

  // Item 0 grows by 20, item 2 grows by 30.
  std::vector<MeasurementDelta> deltas = {
    {"item-0-0", 0, 56.0, 76.0},  // +20
    {"item-0-2", 2, 56.0, 86.0},  // +30
  };

  layout.applyMeasurements(deltas, *cache);

  // Item 0: 76px at Y=0.
  EXPECT_NEAR(getH(*cache, 0, 0), 76.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);

  // Item 1: shifted by +20 (item 0 grew).
  EXPECT_NEAR(getY(*cache, 0, 1), 76.0, 0.1);   // was 56, now 56+20=76

  // Item 2: shifted by +20, at Y=76+56=132.
  EXPECT_NEAR(getY(*cache, 0, 2), 132.0, 0.1);  // was 112, now 112+20=132

  // Items 3,4: shifted by +20+30=50.
  EXPECT_NEAR(getY(*cache, 0, 3), 218.0 + 0.0, 0.1); // item2_y + item2_h = 132 + 86 = 218
  EXPECT_NEAR(getY(*cache, 0, 4), 218.0 + 56.0, 0.1); // 218 + 56 = 274
}

TEST(ListLayout, ApplyMeasurements_ItemAboveFirstDelta_Unchanged) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(4, 56.0)});

  // Only item-0-3 grows.
  MeasurementDelta delta{"item-0-3", 3, 56.0, 120.0};
  layout.applyMeasurements({delta}, *cache);

  // Items 0,1,2: positions unchanged.
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 56.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 112.0, 0.1);

  // Item 3: height = 120, Y = 168.
  EXPECT_NEAR(getH(*cache, 0, 3), 120.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 3), 168.0, 0.1);
}

//MARK: Category 1: Base Geometry & Invariants

TEST(ListLayout, Cat1_UniformHeightAccumulation) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(5, 50.0, 10.0)}); // 50px height, 10px gap

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 60.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 120.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 3), 180.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 4), 240.0, 0.1);
  
  auto totalSize = cache->getTotalContentSize();
  EXPECT_NEAR(totalSize.height, 290.0, 0.1); // (5 * 50) + (4 * 10)
}

TEST(ListLayout, Cat1_VariableHeightAccumulation) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<double> heights = {100.0, 50.0, 200.0};
  layout.computeSections({makeParamsWithHeights(heights, 0.0)});

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 100.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 150.0, 0.1);
  
  auto totalSize = cache->getTotalContentSize();
  EXPECT_NEAR(totalSize.height, 350.0, 0.1);
}

TEST(ListLayout, Cat1_FloatingPointAccumulationGuard) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  constexpr int kCount = 10000;
  constexpr double kH = 33.333333333333336;
  layout.computeSections({makeParams(kCount, kH)});

  double prevBottom = 0.0;
  for (int i = 0; i < kCount; ++i) {
    const double top = getY(*cache, 0, i);
    EXPECT_NEAR(top, prevBottom, 0.01) << "chain break at item " << i;
    EXPECT_NEAR(getH(*cache, 0, i), kH, 0.01);
    prevBottom = top + kH;
  }
  EXPECT_NEAR(getY(*cache, 0, 9999), 333300.0, 0.1);
  EXPECT_NEAR(cache->getTotalContentSize().height, kCount * kH, 1.0);
}

//MARK: Category 2: Boundary Dimensions

TEST(ListLayout, Cat2_EmptyDataset) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(0, 50.0)});

  auto totalSize = cache->getTotalContentSize();
  EXPECT_NEAR(totalSize.height, 0.0, 0.1);
  EXPECT_EQ(cache->getAll().size(), 0) << "Cache should be empty";
}

TEST(ListLayout, Cat2_ZeroHeightItems) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<double> heights = {50.0, 0.0, 100.0};
  layout.computeSections({makeParamsWithHeights(heights, 10.0)});

  // Item 1 (0 height) should sit exactly at the end of Item 0 + gap
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 60.0, 0.1);
  EXPECT_NEAR(getH(*cache, 0, 1), 0.0, 0.1);
  
  // Item 2 should sit exactly at Item 1 + gap
  EXPECT_NEAR(getY(*cache, 0, 2), 70.0, 0.1);
  
  auto totalSize = cache->getTotalContentSize();
  EXPECT_NEAR(totalSize.height, 170.0, 0.1); // 50 + 10 + 0 + 10 + 100
}

TEST(ListLayout, Cat2_NegativeHeightGuard) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Negative heights should be clamped to 0 by the layout engine
  std::vector<double> heights = {50.0, -20.0, 100.0};
  layout.computeSections({makeParamsWithHeights(heights, 10.0)});

  EXPECT_NEAR(getH(*cache, 0, 1), 0.0, 0.1) << "Negative heights must be clamped to 0";
  EXPECT_NEAR(getY(*cache, 0, 2), 70.0, 0.1) << "Y accumulation must not subtract space";
}


//MARK: Category 3: Spacing, Margins & Insets

TEST(ListLayout, Cat3_SectionInsetsAndItemSpacing) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  ListLayoutParams p = makeParams(3, 50.0, 10.0);
  p.sectionInsetTop = 20.0;
  p.sectionInsetBottom = 30.0;
  layout.computeSections({p});

  EXPECT_NEAR(getY(*cache, 0, 0), 20.0, 0.1);  // Inset top
  EXPECT_NEAR(getY(*cache, 0, 1), 80.0, 0.1);  // 20 + 50 + 10
  EXPECT_NEAR(getY(*cache, 0, 2), 140.0, 0.1);

  auto totalSize = cache->getTotalContentSize();
  EXPECT_NEAR(totalSize.height, 220.0, 0.1);
}

TEST(ListLayout, Cat3_ZeroHeightWithGaps) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // 0-height items still get gaps applied in standard list math
  std::vector<double> heights = {50.0, 0.0, 50.0};
  layout.computeSections({makeParamsWithHeights(heights, 10.0)});

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 60.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 70.0, 0.1); // 60 + 0 + 10
}

TEST(ListLayout, Cat3_SeparatorThenItemSpacing) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 8.0);
  p.emitSeparators = true;
  p.separatorHeight = 10.0;
  layout.computeSections({p});

  auto sep = cache->getAttributes("separator-0-0");
  ASSERT_TRUE(sep.has_value());
  EXPECT_NEAR(sep->frame.y, 100.0, 0.1) << "Separator sits below item 0";
  EXPECT_NEAR(getY(*cache, 0, 1), 118.0, 0.1) << "item → separator → itemSpacing";
  EXPECT_NEAR(cache->getTotalContentSize().height, 218.0, 0.1);
}

TEST(ListLayout, Cat3_InsetsWithEmptyList) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  ListLayoutParams p = makeParams(0, 50.0);
  p.sectionInsetTop = 20.0;
  p.sectionInsetBottom = 30.0;
  layout.computeSections({p});

  auto totalSize = cache->getTotalContentSize();
  EXPECT_NEAR(totalSize.height, 50.0, 0.1);
  EXPECT_EQ(cache->getAll().size(), 0);
}

TEST(ListLayout, Cat3_CrossAxisGeometry) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  auto p = makeParams(1, 100.0);
  p.viewportWidth = 390.0;
  p.sectionInsetLeft = 10.0;
  p.sectionInsetRight = 20.0;
  layout.computeSections({p});

  auto attr = cache->getAttributes("item-0-0");
  ASSERT_TRUE(attr.has_value());
  EXPECT_NEAR(attr->frame.x, 10.0, 0.1) << "X must reflect sectionInsetLeft";
  EXPECT_NEAR(attr->frame.width, 360.0, 0.1) << "Width must be viewport - left - right";
}

//MARK: Category 4: Spatial Queries & Windowing

TEST(ListLayout, Cat4_findRangeByPrimary_ExactMatch) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(11, 100.0, 0.0)}); // y: 0, 100, 200...

  // Spec 4.1: viewport [200, 300] covers item 2 exactly [200, 300]
  auto range = cache->findRangeByPrimary(200.0, 300.0, false);

  EXPECT_EQ(range.firstIdx, 2);
  EXPECT_EQ(range.lastIdx, 2);
}

TEST(ListLayout, Cat4_findRangeByPrimary_PartialIntersection) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(11, 100.0, 0.0)});

  // Spec 4.2: viewport [150, 350] intersects items 1..3
  auto range = cache->findRangeByPrimary(150.0, 350.0, false);

  EXPECT_EQ(range.firstIdx, 1);
  EXPECT_EQ(range.lastIdx, 3);
}

TEST(ListLayout, Cat4_findRangeByPrimary_OverscrollBounds) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(5, 50.0, 0.0)}); // Total height = 250

  // Querying negative space (top overscroll) should capture the first item
  auto rangeTop = cache->findRangeByPrimary(-100.0, 25.0, false);
  EXPECT_EQ(rangeTop.firstIdx, 0);

  // Querying past content bounds (bottom overscroll) should capture the last item
  auto rangeBottom = cache->findRangeByPrimary(225.0, 500.0, false);
  EXPECT_EQ(rangeBottom.lastIdx, 4);
}

TEST(ListLayout, Cat4_findRangeByPrimary_GiantIntersect) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // 1 giant item, height = 1000
  layout.computeSections({makeParams(1, 1000.0, 0.0)});

  // Viewport [100, 500] falls entirely inside the giant item [0, 1000]
  auto range = cache->findRangeByPrimary(100.0, 500.0, false);
  
  EXPECT_EQ(range.firstIdx, 0);
  EXPECT_EQ(range.lastIdx, 0);
}

TEST(ListLayout, Cat4_findRangeByPrimary_ZeroHeightViewport) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(11, 100.0, 0.0)});

  // Point at Y=150 lies in item 1 [100, 200)
  auto range = cache->findRangeByPrimary(150.0, 150.0, false);

  EXPECT_EQ(range.firstIdx, 1);
  EXPECT_EQ(range.lastIdx, 1);

  // Boundary Y=100: item 0 bottom and item 1 top both touch the point
  auto boundaryRange = cache->findRangeByPrimary(100.0, 100.0, false);
  EXPECT_EQ(boundaryRange.firstIdx, 0);
  EXPECT_EQ(boundaryRange.lastIdx, 1);
}

TEST(ListLayout, Cat4_findRangeByPrimary_EmptyCache) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  
  // Empty list
  layout.computeSections({makeParams(0, 100.0)});
  
  auto range = cache->findRangeByPrimary(0.0, 800.0, false);
  
  // Should safely return -1 without out-of-bounds segfaults
  EXPECT_EQ(range.firstIdx, -1);
  EXPECT_EQ(range.lastIdx, -1);
}

//MARK: Category 5: Synchronous Mutations

TEST(ListLayout, Cat5_SingleAppend) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(5, 100.0)});
  std::vector<double> yBefore(5), hBefore(5);
  for (int i = 0; i < 5; ++i) {
    yBefore[i] = getY(*cache, 0, i);
    hBefore[i] = getH(*cache, 0, i);
  }
  EXPECT_FALSE(cache->getAttributes("item-0-5").has_value());

  layout.computeSections({makeParams(6, 100.0)});

  for (int i = 0; i < 5; ++i) {
    EXPECT_NEAR(getY(*cache, 0, i), yBefore[i], 0.1) << "Item " << i << " unchanged after append";
    EXPECT_NEAR(getH(*cache, 0, i), hBefore[i], 0.1);
  }
  EXPECT_NEAR(getY(*cache, 0, 5), 500.0, 0.1) << "Appended item computed correctly";
  EXPECT_NEAR(cache->getTotalContentSize().height, 600.0, 0.1);
}

TEST(ListLayout, Cat5_SinglePrepend) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Initial layout with explicit identity keys
  std::vector<std::string> initialKeys = {"id1", "id2", "id3"};
  auto p1 = makeParams(3, 100.0);
  p1.keys = initialKeys;
  layout.computeSections({p1});

  // Simulate Yoga measurements so they survive the cache clear
  for (const auto& key : initialKeys) {
    auto attr = cache->getAttributes(key);
    auto mut = *attr; mut.sizingState = SizingState::Measured;
    cache->setAttributes(mut);
  }
  cache->stashHeights();
  cache->clear();

  // Prepend "id0"
  std::vector<std::string> newKeys = {"id0", "id1", "id2", "id3"};
  auto p2 = makeParams(4, 100.0);
  p2.keys = newKeys;
  layout.computeSections({p2});
  cache->clearStash();

  EXPECT_NEAR(cache->getAttributes("id0")->frame.y, 0.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("id1")->frame.y, 100.0, 0.1)
    << "Pre-existing items shifted down by newItemHeight (100)";
  EXPECT_NEAR(cache->getAttributes("id2")->frame.y, 200.0, 0.1);
}

TEST(ListLayout, Cat5_MidListDelete) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // 1000 items
  std::vector<std::string> keys;
  for (int i = 0; i < 1000; i++) keys.push_back("id" + std::to_string(i));
  
  auto p1 = makeParams(1000, 50.0);
  p1.keys = keys;
  layout.computeSections({p1});

  // Stash
  for (const auto& key : keys) {
    auto attr = cache->getAttributes(key);
    auto mut = *attr; mut.sizingState = SizingState::Measured;
    cache->setAttributes(mut);
  }
  cache->stashHeights();
  cache->clear();

  // Delete index 500 ("id500")
  keys.erase(keys.begin() + 500);
  auto p2 = makeParams(999, 50.0);
  p2.keys = keys;
  layout.computeSections({p2});
  cache->clearStash();

  // Item 499 unchanged
  EXPECT_NEAR(cache->getAttributes("id499")->frame.y, 24950.0, 0.1);
  // Item 501 was at 25050 (501 * 50). It shifted up by 50px to 25000.
  EXPECT_NEAR(cache->getAttributes("id501")->frame.y, 25000.0, 0.1);
  EXPECT_NEAR(cache->getTotalContentSize().height, 49950.0, 0.1) << "ContentHeight decreases";
}

TEST(ListLayout, Cat5_MidListResize) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(1000, 100.0)});

  // Item 500 changes 100 -> 250 (delta = +150)
  MeasurementDelta delta{"item-0-500", 500, 100.0, 250.0, MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);

  EXPECT_NEAR(getY(*cache, 0, 499), 49900.0, 0.1) << "Items before resize unchanged";
  // Item 501 was at 50100. Now shifted down by 150.
  EXPECT_NEAR(getY(*cache, 0, 501), 50250.0, 0.1) << "Items after resize shift down by 150";
}

TEST(ListLayout, Cat5_BatchClear) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(100, 50.0)});
  EXPECT_NEAR(cache->getTotalContentSize().height, 5000.0, 0.1);

  // Mutate N items to 0 items
  cache->clear();
  layout.computeSections({makeParams(0, 50.0)});

  EXPECT_EQ(cache->getAll().size(), 0) << "Avoids dangling pointers";
  EXPECT_NEAR(cache->getTotalContentSize().height, 0.0, 0.1) << "Resets ContentHeight = 0";
}

TEST(ListLayout, Cat5_MidListInsert) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Initial: 3 items (id0, id1, id2), est = 50
  std::vector<std::string> initialKeys = {"id0", "id1", "id2"};
  auto p1 = makeParams(3, 50.0);
  p1.keys = initialKeys;
  layout.computeSections({p1});

  // Simulate Yoga measuring item 1 as 100px (instead of 50)
  auto attr = cache->getAttributes("id1");
  auto mut = *attr; mut.sizingState = SizingState::Measured; mut.frame.height = 100.0;
  cache->setAttributes(mut);

  cache->stashHeights();
  cache->clear();

  // Insert "idNEW" at index 1. Array: id0, idNEW, id1, id2
  std::vector<std::string> newKeys = {"id0", "idNEW", "id1", "id2"};
  auto p2 = makeParams(4, 50.0); // est = 50
  p2.keys = newKeys;
  layout.computeSections({p2});
  cache->clearStash();

  // id0 is at 0, height 50 (estimated)
  EXPECT_NEAR(cache->getAttributes("id0")->frame.y, 0.0, 0.1);
  // idNEW is at 50, height 50 (estimated)
  EXPECT_NEAR(cache->getAttributes("idNEW")->frame.y, 50.0, 0.1);
  // id1 is at 100, height 100 (preserved from stash)
  EXPECT_NEAR(cache->getAttributes("id1")->frame.y, 100.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("id1")->frame.height, 100.0, 0.1);
  // id2 is at 200, height 50 (estimated)
  EXPECT_NEAR(cache->getAttributes("id2")->frame.y, 200.0, 0.1);
}

TEST(ListLayout, Cat5_ComplexBatchMutation) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Initial: A, B, C, D
  std::vector<std::string> initialKeys = {"A", "B", "C", "D"};
  auto p1 = makeParams(4, 50.0);
  p1.keys = initialKeys;
  layout.computeSections({p1});

  // Measure all to 100px
  for (const auto& key : initialKeys) {
    auto attr = cache->getAttributes(key);
    auto mut = *attr; mut.sizingState = SizingState::Measured; mut.frame.height = 100.0;
    cache->setAttributes(mut);
  }

  cache->stashHeights();
  cache->clear();

  // Batch Update: Delete B and D. Move C to top. Insert NEW at end.
  // New Array: C, A, NEW
  std::vector<std::string> newKeys = {"C", "A", "NEW"};
  auto p2 = makeParams(3, 50.0); // est = 50
  p2.keys = newKeys;
  layout.computeSections({p2});
  cache->clearStash();

  // C moved to top, kept 100px
  EXPECT_NEAR(cache->getAttributes("C")->frame.y, 0.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("C")->frame.height, 100.0, 0.1);
  // A moved to index 1, kept 100px
  EXPECT_NEAR(cache->getAttributes("A")->frame.y, 100.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("A")->frame.height, 100.0, 0.1);
  // NEW inserted at end, got estimated 50px
  EXPECT_NEAR(cache->getAttributes("NEW")->frame.y, 200.0, 0.1);
  EXPECT_NEAR(cache->getAttributes("NEW")->frame.height, 50.0, 0.1);
}

TEST(ListLayout, Cat5_DeleteFirstItem_RemovesGhostGap) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<std::string> keys = {"A", "B", "C"};
  auto p = makeParams(3, 100.0, 10.0);
  p.sectionInsetTop = 20.0;
  p.keys = keys;
  layout.computeSections({p});

  EXPECT_NEAR(cache->getAttributes("B")->frame.y, 130.0, 0.1);

  for (const auto& k : keys) {
    auto attr = cache->getAttributes(k);
    auto mut = *attr; mut.sizingState = SizingState::Measured;
    cache->setAttributes(mut);
  }
  cache->stashHeights();
  cache->clear();

  keys.erase(keys.begin()); // Now ["B", "C"]
  p.itemCount = 2;
  p.keys = keys;
  layout.computeSections({p});
  cache->clearStash();

  // B is now the first item. Must snap to sectionInsetTop (20.0)
  EXPECT_NEAR(cache->getAttributes("B")->frame.y, 20.0, 0.1) << "New first item must snap to sectionInsetTop";
}

TEST(ListLayout, Cat5_GapPreservationOnDelete) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<std::string> keys = {"A", "B", "C"};
  auto p = makeParams(3, 100.0, 10.0); // 10px gap
  p.keys = keys;
  layout.computeSections({p});

  EXPECT_NEAR(cache->getAttributes("C")->frame.y, 220.0, 0.1);

  cache->clear();
  keys = {"A", "C"};
  p.itemCount = 2;
  p.keys = keys;
  layout.computeSections({p});

  // C is now at index 1. It should be at 110 (100 + 10 gap).
  EXPECT_NEAR(cache->getAttributes("C")->frame.y, 110.0, 0.1) << "Gap must be consumed when middle item is deleted";
}

TEST(ListLayout, Cat5_TotalReplacement_Swap) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<std::string> keys1 = {"A", "B", "C"};
  auto p1 = makeParams(3, 100.0);
  p1.keys = keys1;
  layout.computeSections({p1});

  cache->stashHeights();
  cache->clear();

  std::vector<std::string> keys2 = {"X", "Y", "Z"};
  auto p2 = makeParams(3, 50.0);
  p2.keys = keys2;
  layout.computeSections({p2});
  cache->clearStash();

  EXPECT_NEAR(cache->getAttributes("Z")->frame.y, 100.0, 0.1) << "Total swap must discard old stash and use new estimates";
  EXPECT_FALSE(cache->getAttributes("A").has_value()) << "Old keys must not exist in cache";
}

//MARK: Category 6: Estimation & Caching

TEST(ListLayout, Cat6_CacheInitialization) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // estimatedHeight = 50, 100 items
  layout.computeSections({makeParams(100, 50.0)});

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 99), 4950.0, 0.1) << "Layout state pre-fills with Y offsets";
  EXPECT_NEAR(cache->getTotalContentSize().height, 5000.0, 0.1);
}

TEST(ListLayout, Cat6_CacheOverride) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  layout.computeSections({makeParams(100, 50.0)});

  // Item 10 measured at 120px (shift = +70)
  MeasurementDelta delta{"item-0-10", 10, 50.0, 120.0, MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);

  EXPECT_NEAR(getH(*cache, 0, 10), 120.0, 0.1) << "Item[10] cache invalidates/overrides";
  EXPECT_NEAR(getY(*cache, 0, 11), 620.0, 0.1) << "Items 11..99 shift down by 70px"; // (11*50)+70
  EXPECT_NEAR(getY(*cache, 0, 99), 5020.0, 0.1);
}

TEST(ListLayout, Cat6_EstimationShift) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // Initial layout with est=50
  layout.computeSections({makeParams(100, 50.0)});

  // Simulate item 0 and 1 actually mounting and measuring
  auto a0 = cache->getAttributes("item-0-0");
  auto m0 = *a0; m0.sizingState = SizingState::Measured; m0.frame.height = 50.0;
  cache->setAttributes(m0);

  auto a1 = cache->getAttributes("item-0-1");
  auto m1 = *a1; m1.sizingState = SizingState::Measured; m1.frame.height = 60.0;
  cache->setAttributes(m1);

  cache->stashHeights();
  cache->clear();

  // Re-render occurs, estimation drops from 50 to 75
  layout.computeSections({makeParams(100, 75.0)});
  cache->clearStash();

  EXPECT_NEAR(getH(*cache, 0, 0), 50.0, 0.1) << "Measured items retain true heights";
  EXPECT_NEAR(getH(*cache, 0, 1), 60.0, 0.1);
  EXPECT_NEAR(getH(*cache, 0, 2), 75.0, 0.1) << "Unmeasured items recalculate to new estimate";

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 50.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 2), 110.0, 0.1); // 50 + 60
  EXPECT_NEAR(getY(*cache, 0, 3), 185.0, 0.1); // 110 + 75
}

TEST(ListLayout, Cat6_ZeroHeightEstimationFallback) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  // estimate = 0.0
  layout.computeSections({makeParams(10, 0.0)});

  // All 10 items should stack at Y=0
  EXPECT_NEAR(getY(*cache, 0, 9), 0.0, 0.1);
  EXPECT_NEAR(cache->getTotalContentSize().height, 0.0, 0.1);

  // Measure one item to 100px
  MeasurementDelta delta{"item-0-0", 0, 0.0, 100.0, MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);

  // Item 1-9 should shift down to Y=100
  EXPECT_NEAR(getY(*cache, 0, 9), 100.0, 0.1) << "Items should expand gracefully from 0-height estimates";
}

TEST(ListLayout, Cat6_AsymmetricEstimationArrays) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::vector<double> heights(10);
  for (int i = 0; i < 10; ++i) heights[i] = 100.0 + i * 10.0;
  auto p = makeParamsWithHeights(heights);
  p.itemCount = 100;
  p.itemHeight = 50.0;

  layout.computeSections({p});

  double expectedTop = 0.0;
  for (int i = 0; i < 10; ++i) {
    EXPECT_NEAR(getY(*cache, 0, i), expectedTop, 0.1) << "index " << i;
    expectedTop += heights[i];
  }
  EXPECT_NEAR(getY(*cache, 0, 10), expectedTop, 0.1) << "Index 10 falls back to scalar estimate";
  EXPECT_NEAR(getY(*cache, 0, 99), expectedTop + 89 * 50.0, 0.1);
}

TEST(ListLayout, Cat6_NegativeYogaMeasurements) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  
  layout.computeSections({makeParams(2, 100.0)});
  
  // Simulate Yoga returning a negative height (e.g. invalid flex shrink)
  MeasurementDelta delta{"item-0-0", 0, 100.0, -50.0, MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);
  
  auto attr = cache->getAttributes("item-0-0");
  ASSERT_TRUE(attr.has_value());
  
  // Engine should clamp to 0 instead of accepting -50
  EXPECT_NEAR(attr->frame.height, 0.0, 0.1) << "applyMeasurements must clamp negative heights to 0";
  EXPECT_NEAR(getY(*cache, 0, 1), 0.0, 0.1) << "Subsequent item must not accumulate negative space";
}

//MARK: Category 7: Fabric & JS Edge Cases

TEST(ListLayout, Cat7_NaN_SpacingAndInsets) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(3, 100.0);
  p.itemSpacing = std::nan("1");
  p.sectionInsetTop = std::nan("1");
  
  layout.computeSections({p});

  auto attr = cache->getAttributes("item-0-0");
  ASSERT_TRUE(attr.has_value());
  EXPECT_FALSE(std::isnan(attr->frame.y)) << "Engine must guard against NaN poisoning from sectionInsetTop";
  
  auto attr2 = cache->getAttributes("item-0-1");
  EXPECT_FALSE(std::isnan(attr2->frame.y)) << "Engine must guard against NaN poisoning from itemSpacing";
}

TEST(ListLayout, Cat7_NaN_ItemHeight) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  
  layout.computeSections({makeParams(2, 100.0)});
  
  // Simulate JS passing NaN for a height measurement
  rncv::MeasurementDelta delta{"item-0-0", 0, 100.0, std::nan("1"), rncv::MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);
  
  auto attr = cache->getAttributes("item-0-0");
  EXPECT_FALSE(std::isnan(attr->frame.height)) << "Engine must clamp NaN measurements to 0 or original estimate";
  EXPECT_FALSE(std::isnan(getY(*cache, 0, 1))) << "Subsequent items must not inherit NaN Y coordinates";
}

TEST(ListLayout, Cat7_EmptyStringCacheKeys) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(3, 100.0);
  p.keys = {"", "", ""};
  
  layout.computeSections({p});

  EXPECT_TRUE(cache->getAttributes("item-0-0").has_value()) << "Must fall back to positional keys when provided key is empty string";
}

TEST(ListLayout, Cat7_SeparatorsVsGaps) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 0.0); // 0 gap
  p.emitSeparators = true;
  p.separatorHeight = 10.0;
  layout.computeSections({p});

  EXPECT_NEAR(getY(*cache, 0, 1), 110.0, 0.1);
  auto size = cache->getTotalContentSize();
  EXPECT_NEAR(size.height, 210.0, 0.1);
  EXPECT_FALSE(cache->getAttributes("separator-0-1").has_value())
      << "No separator after the final item";
}

TEST(ListLayout, Cat7_SubPixelRounding) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  // 3 items at exactly 33.333333333333336
  std::vector<double> heights = {33.333333333333336, 33.333333333333336, 33.333333333333336};
  auto p = makeParamsWithHeights(heights, 0.0);
  layout.computeSections({p});

  auto size = cache->getTotalContentSize();
  // 3 * 33.333333333333336 = 100.0 exactly in IEEE 754 float math
  EXPECT_NEAR(size.height, 100.0, 0.0001) << "Sub-pixel accumulation must not drop floating remainders";
}

TEST(ListLayout, Cat7_DoublePrecision_NoOverflow) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  // 50,000 items, each 100,000 pixels tall.
  // Total = 5,000,000,000 (5 billion) pixels.
  // A 32-bit integer would overflow at 2.14 billion and become negative.
  layout.computeSections({makeParams(50000, 100000.0)});

  auto size = cache->getTotalContentSize();
  
  // Verify standard double precision cleanly holds 5 billion without wrapping
  EXPECT_NEAR(size.height, 5000000000.0, 0.1) << "Geometry must use 64-bit doubles to prevent 32-bit integer overflow";
  EXPECT_NEAR(getY(*cache, 0, 49999), 4999900000.0, 0.1);
}

//MARK: Category 8: Window Controller Math

TEST(ListLayout, Cat8_WindowController_FixedRanges) {
  auto state = rncv::WindowController::computeRanges(
      0.0, 1000.0, 50, 100.0, 1.0, 0.0, 0.0
  );

  EXPECT_EQ(state.visible.first, 0);
  EXPECT_EQ(state.visible.last, 11);  // +1 overscan buffer in WindowController
  EXPECT_EQ(state.render.first, 0);
  EXPECT_EQ(state.render.last, 21);
}

TEST(ListLayout, Cat8_WindowController_VariableRanges) {
  std::vector<double> positions = {0.0, 100.0, 150.0, 350.0, 450.0};
  
  auto state = rncv::WindowController::computeVariableRanges(
      120.0, 200.0, positions.data(), 5, 5, 1.0, 0.0
  );

  EXPECT_EQ(state.visible.first, 1);
  EXPECT_EQ(state.visible.last, 3);
}

TEST(ListLayout, Cat8_WindowController_VelocityExpansion) {
  auto fastDown = rncv::WindowController::computeRanges(
      5000.0, 1000.0, 1000, 100.0, 1.0, 0.0, 4.0
  );

  auto fastUp = rncv::WindowController::computeRanges(
      5000.0, 1000.0, 1000, 100.0, 1.0, 0.0, -4.0
  );

  EXPECT_GT(fastDown.render.last, fastUp.render.last) << "Lead multiplier must expand downwards";
  EXPECT_LT(fastUp.render.first, fastDown.render.first) << "Lead multiplier must expand upwards";
}

TEST(ListLayout, Cat8_WindowController_ApplyBudget) {
  rncv::Range render{10, 40};
  rncv::Range visible{20, 25};
  
  rncv::Range budgeted = rncv::WindowController::applyBudget(render, visible, 10.0, 100.0, 100.0, 1);
  
  EXPECT_LE(budgeted.last - budgeted.first + 1, 10) << "Must respect budget limit";
  EXPECT_LE(budgeted.first, visible.first) << "Must not trim visible bounds";
  EXPECT_GE(budgeted.last, visible.last) << "Must not trim visible bounds";
}

TEST(ListLayout, Cat8_BidirectionalPrepend) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  cache->setMVCEnabled(true);

  // Initial list: 10 items (id0...id9), 50px each.
  std::vector<std::string> initialKeys;
  for (int i=0; i<10; i++) initialKeys.push_back("id" + std::to_string(i));
  auto p1 = makeParams(10, 50.0);
  p1.keys = initialKeys;
  layout.computeSections({p1});

  // Viewport is scrolled to Y=200 (Item 4 is at the top)
  cache->setScrollOffset(0.0, 200.0, 0.0);
  cache->snapshotAnchor(); // Anchors onto "id4" at Y=200

  // Prepend 5 items.
  std::vector<std::string> newKeys;
  for (int i=0; i<5; i++) newKeys.push_back("new" + std::to_string(i));
  for (int i=0; i<10; i++) newKeys.push_back("id" + std::to_string(i));
  
  auto p2 = makeParams(15, 50.0);
  p2.keys = newKeys;
  layout.computeSections({p2});

  // computeCorrection calculates how much the anchor shifted
  double correction = cache->computeCorrection();

  // 5 prepended items * 50px = 250px shift
  EXPECT_NEAR(correction, 250.0, 0.1) << "Engine must inject contentOffset correction of +250 to lock viewport";
  
  // target should be original scroll (200) + correction (250)
  double target = cache->consumePendingScrollTarget();
  EXPECT_NEAR(target, 450.0, 0.1);
}

TEST(ListLayout, Cat8_MaintainVisibleContent_Expansion) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  cache->setMVCEnabled(true);

  layout.computeSections({makeParams(20, 100.0)});

  // Viewport scrolled to Y=1000 (Item 10 is at the top)
  cache->setScrollOffset(0.0, 1000.0, 0.0);
  cache->snapshotAnchor(); // Anchors onto Item 10

  // Item 5 (above the viewport) expands from 100px to 400px (+300 delta)
  rncv::MeasurementDelta delta{"item-0-5", 5, 100.0, 400.0, rncv::MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);

  double correction = cache->computeCorrection();

  EXPECT_NEAR(correction, 300.0, 0.1) << "Engine calculates scroll delta to pin Item 10, pushing expansion downward";
  
  double target = cache->consumePendingScrollTarget();
  EXPECT_NEAR(target, 1300.0, 0.1); // Original 1000 + 300
}

//MARK: Category 9: Supplementary Views

TEST(ListLayout, Cat9_SectionHeaderFooterFlow) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 0.0);
  p.headerHeight = 50.0;
  p.footerHeight = 30.0;
  layout.computeSections({p});

  auto hdr = cache->getAttributes("item-0-header");
  auto ftr = cache->getAttributes("item-0-footer");

  ASSERT_TRUE(hdr.has_value()) << "Engine must emit header attribute";
  ASSERT_TRUE(ftr.has_value()) << "Engine must emit footer attribute";

  EXPECT_NEAR(hdr->frame.y, 0.0, 0.1);
  EXPECT_NEAR(hdr->frame.height, 50.0, 0.1);

  EXPECT_NEAR(getY(*cache, 0, 0), 50.0, 0.1) << "Items must be pushed down by the header";
  EXPECT_NEAR(getY(*cache, 0, 1), 150.0, 0.1);

  EXPECT_NEAR(ftr->frame.y, 250.0, 0.1) << "Footer must sit exactly after the last item";
  EXPECT_NEAR(cache->getTotalContentSize().height, 280.0, 0.1);
}

TEST(ListLayout, Cat9_EmptySectionHeaderFooter) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(0, 100.0);
  p.headerHeight = 50.0;
  p.footerHeight = 30.0;
  layout.computeSections({p});

  auto ftr = cache->getAttributes("item-0-footer");
  ASSERT_TRUE(ftr.has_value());

  EXPECT_NEAR(ftr->frame.y, 50.0, 0.1) << "Footer must sit directly below header in empty list";
  EXPECT_NEAR(cache->getTotalContentSize().height, 80.0, 0.1);
}

TEST(ListLayout, Cat9_SupplementaryCacheFlags) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(1, 100.0);
  p.headerHeight = 50.0;
  layout.computeSections({p});

  auto hdr = cache->getAttributes("item-0-header");
  ASSERT_TRUE(hdr.has_value());
  EXPECT_TRUE(hdr->isSupplementary);
  EXPECT_EQ(hdr->supplementaryKind, "header");
  EXPECT_FALSE(hdr->isDecoration);
}

TEST(ListLayout, Cat9_ZeroHeightSuppression) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(1, 100.0);
  p.headerHeight = 0.0;
  p.footerHeight = 0.0;
  layout.computeSections({p});

  EXPECT_FALSE(cache->getAttributes("item-0-header").has_value()) << "Zero-height headers must not be emitted";
  EXPECT_FALSE(cache->getAttributes("item-0-footer").has_value()) << "Zero-height footers must not be emitted";
}

//MARK: Category 10: Decorative Views

TEST(ListLayout, Cat10_SectionBackgroundUnion) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 0.0);
  p.headerHeight = 50.0;
  p.footerHeight = 30.0;
  p.emitSectionBackground = true;
  layout.computeSections({p});

  auto bg = cache->getAttributes("decoration-0-sectionBackground");
  ASSERT_TRUE(bg.has_value()) << "Engine must emit section background decoration";

  EXPECT_TRUE(bg->isDecoration);
  EXPECT_EQ(bg->decorationKind, "sectionBackground");
  EXPECT_NEAR(bg->frame.y, 0.0, 0.1) << "Background must start at the top of the header";
  EXPECT_NEAR(bg->frame.height, 280.0, 0.1) << "Background must encompass header + items + footer";
}

TEST(ListLayout, Cat10_DecorativeResizing) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0);
  p.emitSectionBackground = true;
  layout.computeSections({p});

  auto bgBefore = cache->getAttributes("decoration-0-sectionBackground");
  ASSERT_TRUE(bgBefore.has_value());
  double heightBefore = bgBefore->frame.height;

  // Expand Item 1 from 100px to 300px (+200px)
  rncv::MeasurementDelta delta{"item-0-1", 1, 100.0, 300.0, rncv::MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);

  auto bgAfter = cache->getAttributes("decoration-0-sectionBackground");
  EXPECT_NEAR(bgAfter->frame.height, heightBefore + 200.0, 0.1) << "Section background must automatically resize when items mutate";
}

TEST(ListLayout, Cat10_ItemSeparators) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 0.0); // No native gap
  p.emitSeparators = true;
  p.separatorHeight = 10.0;
  layout.computeSections({p});

  // There should be exactly 1 separator between item 0 and item 1
  auto sep = cache->getAttributes("separator-0-0");
  ASSERT_TRUE(sep.has_value()) << "Engine must emit separator decoration";

  EXPECT_TRUE(sep->isDecoration);
  EXPECT_EQ(sep->decorationKind, "separator");
  EXPECT_NEAR(sep->frame.y, 100.0, 0.1) << "Separator sits exactly below Item 0";
  EXPECT_NEAR(sep->frame.height, 10.0, 0.1);

  EXPECT_NEAR(getY(*cache, 0, 1), 110.0, 0.1) << "Item 1 must be pushed down by the separator";
  EXPECT_NEAR(cache->getTotalContentSize().height, 210.0, 0.1);
}


//MARK: Category 11: LTR cross-axis (RTL swap not yet implemented — see spec 11.1–11.3)

TEST(ListLayout, Cat11_LTRSectionInsets) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(1, 100.0);
  p.viewportWidth = 400.0;
  p.sectionInsetLeft = 10.0;  // In LTR: left=10, right=30 -> x=10, width=360
  p.sectionInsetRight = 30.0;
  layout.computeSections({p});

  auto attr = cache->getAttributes("item-0-0");
  ASSERT_TRUE(attr.has_value());
  EXPECT_NEAR(attr->frame.x, 10.0, 0.1);
  EXPECT_NEAR(attr->frame.width, 360.0, 0.1);
}

TEST(ListLayout, Cat11_LTRSeparatorInsets) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 0.0);
  p.viewportWidth = 400.0;
  p.emitSeparators = true;
  p.separatorHeight = 10.0;
  p.separatorInsetLeading = 15.0;
  p.separatorInsetTrailing = 5.0;
  layout.computeSections({p});

  auto sep = cache->getAttributes("separator-0-0");
  ASSERT_TRUE(sep.has_value());
  // LTR: x = insetLeft + insetLeading = 0 + 15 = 15. width = 400 - 15 - 5 = 380.
  EXPECT_NEAR(sep->frame.x, 15.0, 0.1);
  EXPECT_NEAR(sep->frame.width, 380.0, 0.1);
}

TEST(ListLayout, Cat11_LTRSectionBackgroundInsets) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(1, 100.0);
  p.viewportWidth = 400.0;
  p.emitSectionBackground = true;
  p.sectionBackgroundInsetLeft = 10.0;
  p.sectionBackgroundInsetRight = 20.0;
  layout.computeSections({p});

  auto bg = cache->getAttributes("decoration-0-sectionBackground");
  ASSERT_TRUE(bg.has_value());
  EXPECT_NEAR(bg->frame.x, 10.0, 0.1);
  EXPECT_NEAR(bg->frame.width, 370.0, 0.1); // 400 - 10 - 20
}

//MARK: Category 12: Spacing & Insets Matrix

TEST(ListLayout, Cat12_SectionInsetsVsMargins) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 10.0);
  p.sectionInsetTop = 20.0;
  p.sectionInsetBottom = 20.0;
  layout.computeSections({p});

  EXPECT_NEAR(getY(*cache, 0, 0), 20.0, 0.1);  // top inset
  EXPECT_NEAR(getY(*cache, 0, 1), 130.0, 0.1); // 20 + 100 + 10

  // 20 (top) + 100 + 10 (gap) + 100 + 20 (bottom) = 250
  auto size = cache->getTotalContentSize();
  EXPECT_NEAR(size.height, 250.0, 0.1);
}

TEST(ListLayout, Cat12_InterSectionSpacing) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0, 0.0);
  p0.sectionInsetTop = 10.0;
  p0.sectionInsetBottom = 10.0;
  p0.sectionSpacing = 50.0; // Inter-section spacing after Section 0

  auto p1 = makeParams(1, 100.0, 0.0);
  p1.headerHeight = 30.0;
  p1.sectionInsetTop = 10.0;

  layout.computeSections({p0, p1});

  // Sec 0: 10 (top) + 100 + 100 + 10 (bottom) = 220
  // Sec 1 header starts at 220 + 50 (spacing) = 270
  auto hdr1 = cache->getAttributes("item-1-header");
  ASSERT_TRUE(hdr1.has_value());
  EXPECT_NEAR(hdr1->frame.y, 270.0, 0.1);

  // Sec 1 Item[1,0] starts at 270 + 30 (header) + 10 (insetTop) = 310
  EXPECT_NEAR(getY(*cache, 1, 0), 310.0, 0.1);
}

TEST(ListLayout, Cat12_MultiSectionSpatialQuery) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0, 0.0);
  p0.sectionInsetTop = 10.0;
  p0.sectionInsetBottom = 10.0;
  p0.sectionSpacing = 80.0;
  p0.flatIndexBase = 0;

  auto p1 = makeParams(2, 100.0, 0.0);
  p1.sectionInsetTop = 10.0;
  p1.flatIndexBase = 2;

  layout.computeSections({p0, p1});

  // Sec 0 items: [10, 110], [110, 210]. Sec 0 end: 220.
  // Sec 1 items: start at 220 + 80 + 10 = 310. Sec 1 Item 0: [310, 410].
  // Viewport [200, 500] covers 200..220 (Sec0 Item 1) and 310..410 (Sec1 Item 0).
  auto range = cache->findRangeByPrimary(200.0, 500.0, false);

  // Sec 0 Item 1 has flatIndex 1, Sec 1 Item 0 has flatIndex 2.
  // Range should span flatIndex 1 to flatIndex 3 (Sec 1 Item 1).
  EXPECT_EQ(range.firstIdx, 1);
  EXPECT_GE(range.lastIdx, 2);
}

//MARK: Category 1 — spec gaps filled

TEST(ListLayout, Cat1_SingleItem) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  layout.computeSections({makeParams(1, 100.0)});
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getH(*cache, 0, 0), 100.0, 0.1);
  EXPECT_NEAR(cache->getTotalContentSize().height, 100.0, 0.1);
}

TEST(ListLayout, Cat1_UniformChainInvariant) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  constexpr int kCount = 10000;
  layout.computeSections({makeParams(kCount, 50.0, 10.0)});
  double prevBottom = 0.0;
  for (int i = 0; i < kCount; ++i) {
    const double top = getY(*cache, 0, i);
    EXPECT_NEAR(top, prevBottom + (i > 0 ? 10.0 : 0.0), 0.01) << "item " << i;
    EXPECT_NEAR(getH(*cache, 0, i), 50.0, 0.01);
    prevBottom = top + getH(*cache, 0, i);
  }
  EXPECT_NEAR(cache->getTotalContentSize().height, kCount * 50.0 + (kCount - 1) * 10.0, 1.0);
}

TEST(ListLayout, Cat1_3_VariableHeightFuzz) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  std::mt19937 rng(42);
  std::uniform_real_distribution<double> dist(1.0, 200.0);
  std::vector<double> heights(1000);
  for (int i = 0; i < 1000; ++i) heights[i] = dist(rng);

  layout.computeSections({makeParamsWithHeights(heights)});

  double prevBottom = 0.0;
  for (int i = 0; i < 1000; ++i) {
    const double top = getY(*cache, 0, i);
    EXPECT_NEAR(top, prevBottom, 0.01) << "overlap at item " << i;
    EXPECT_NEAR(getH(*cache, 0, i), heights[i], 0.01);
    prevBottom = top + heights[i];
  }
}

TEST(ListLayout, Cat1_5_GiantDatasetSmoke) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);

  constexpr int kCount = 1000000;
  layout.computeSections({makeParams(kCount, 1.0)});
  EXPECT_NEAR(getY(*cache, 0, kCount - 1), static_cast<double>(kCount - 1), 0.1);
  EXPECT_NEAR(cache->getTotalContentSize().height, static_cast<double>(kCount), 0.1);
}

TEST(ListLayout, Cat2_PureZeroHeightItems) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  std::vector<double> heights(100, 0.0);
  layout.computeSections({makeParamsWithHeights(heights)});
  EXPECT_NEAR(getY(*cache, 0, 99), 0.0, 0.1);
  EXPECT_NEAR(cache->getTotalContentSize().height, 0.0, 0.1);
  auto range = cache->findRangeByPrimary(0.0, 100.0, false);
  EXPECT_EQ(range.firstIdx, 0);
  EXPECT_EQ(range.lastIdx, 99);
}

TEST(ListLayout, Cat2_GiantCell) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  layout.computeSections({makeParams(1, 50000.0)});
  EXPECT_NEAR(getH(*cache, 0, 0), 50000.0, 0.1);
  auto range = cache->findRangeByPrimary(1000.0, 2000.0, false);
  EXPECT_EQ(range.firstIdx, 0);
  EXPECT_EQ(range.lastIdx, 0);
}

TEST(ListLayout, Cat7_InfinityItemHeight) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  layout.computeSections({makeParams(2, 100.0)});
  MeasurementDelta delta{"item-0-0", 0, 100.0, std::numeric_limits<double>::infinity(),
                         MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);
  EXPECT_TRUE(std::isfinite(getH(*cache, 0, 0)));
  EXPECT_TRUE(std::isfinite(getY(*cache, 0, 1)));
}

TEST(ListLayout, Cat12_ZIndexCacheDepthInvariants) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0);
  p.headerHeight = 50.0;
  p.footerHeight = 30.0;
  p.emitSectionBackground = true;
  p.emitSeparators = true;
  layout.computeSections({p});

  auto bg   = cache->getAttributes("decoration-0-sectionBackground");
  auto item = cache->getAttributes("item-0-0");
  auto sep  = cache->getAttributes("separator-0-0");
  auto hdr  = cache->getAttributes("item-0-header");

  ASSERT_TRUE(bg.has_value());
  ASSERT_TRUE(item.has_value());
  ASSERT_TRUE(sep.has_value());
  ASSERT_TRUE(hdr.has_value());

  EXPECT_EQ(bg->zIndex, -1) << "Section background must sit behind items";
  EXPECT_EQ(item->zIndex, 0);
  EXPECT_EQ(sep->zIndex, 0);
  EXPECT_EQ(hdr->zIndex, 0);
  EXPECT_LT(bg->zIndex, item->zIndex);
}

TEST(ListLayout, Cat12_ZeroItemSectionInsetAndSpacing) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(0, 100.0); // 0 items
  p0.headerHeight = 30.0;
  p0.sectionInsetTop = 10.0;
  p0.sectionInsetBottom = 10.0;
  p0.sectionSpacing = 20.0;

  auto p1 = makeParams(1, 100.0);
  p1.headerHeight = 20.0;

  layout.computeSections({p0, p1});

  // Sec 0: header=30 + insetTop=10 + insetBottom=10 + spacing=20 = 70.
  // Sec 1 Header starts at Y = 70.
  auto hdr1 = cache->getAttributes("item-1-header");
  ASSERT_TRUE(hdr1.has_value());
  EXPECT_NEAR(hdr1->frame.y, 70.0, 0.1);
}

TEST(ListLayout, Cat12_MultiSectionMeasurementCascade) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0);
  p0.footerHeight = 30.0;
  auto p1 = makeParams(2, 100.0);
  layout.computeSections({p0, p1});

  // Sec 0 items: y=0, y=100. Footer at 200. Sec 1 items: y=230, y=330.
  EXPECT_NEAR(getY(*cache, 1, 0), 230.0, 0.1);
  auto ftr0Before = cache->getAttributes("item-0-footer");
  ASSERT_TRUE(ftr0Before.has_value());
  EXPECT_NEAR(ftr0Before->frame.y, 200.0, 0.1);

  rncv::MeasurementDelta delta{"item-0-0", 0, 100.0, 200.0, rncv::MeasurementAxis::Height};
  layout.applyMeasurements({delta}, *cache);

  EXPECT_NEAR(getY(*cache, 0, 1), 200.0, 0.1);
  EXPECT_NEAR(getY(*cache, 1, 0), 330.0, 0.1) << "applyMeasurements in Sec 0 must cascade into Sec 1";
  EXPECT_NEAR(getY(*cache, 1, 1), 430.0, 0.1);
  auto ftr0After = cache->getAttributes("item-0-footer");
  ASSERT_TRUE(ftr0After.has_value());
  EXPECT_NEAR(ftr0After->frame.y, 300.0, 0.1) << "Sec 0 footer shifts with expanded item";
}

//MARK: Category 13: Cross-Axis Alignment (V-List)

TEST(ListLayout, Cat13_VListItemFullWidthFrame) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(3, 100.0);
  p.viewportWidth = 400.0;
  p.sectionInsetLeft = 10.0;
  p.sectionInsetRight = 30.0;
  layout.computeSections({p});

  for (int i = 0; i < 3; ++i) {
    auto attr = cache->getAttributes("item-0-" + std::to_string(i));
    ASSERT_TRUE(attr.has_value());
    EXPECT_NEAR(attr->frame.x, 10.0, 0.1) << "X must strictly equal sectionInsetLeft";
    EXPECT_NEAR(attr->frame.width, 360.0, 0.1) << "Width must strictly equal viewport - left - right";
  }
}

TEST(ListLayout, Cat13_VListSupplementaryFullWidthFrame) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(1, 100.0);
  p.viewportWidth = 400.0;
  p.sectionInsetLeft = 10.0;
  p.sectionInsetRight = 30.0;
  p.headerHeight = 50.0;
  p.footerHeight = 40.0;
  layout.computeSections({p});

  auto hdr = cache->getAttributes("item-0-header");
  auto ftr = cache->getAttributes("item-0-footer");

  ASSERT_TRUE(hdr.has_value());
  ASSERT_TRUE(ftr.has_value());

  EXPECT_NEAR(hdr->frame.x, 10.0, 0.1);
  EXPECT_NEAR(hdr->frame.width, 360.0, 0.1) << "Header must span full cross-axis width";

  EXPECT_NEAR(ftr->frame.x, 10.0, 0.1);
  EXPECT_NEAR(ftr->frame.width, 360.0, 0.1) << "Footer must span full cross-axis width";
}

//MARK: Category 18: Programmatic Scroll Alignment (via ScrollAlignment.cpp)

TEST(ListLayout, Cat18_ScrollToIndex_Top) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  layout.computeSections({makeParams(100, 50.0)});

  ScrollTargetRequest req;
  req.key = "item-0-50";
  req.viewportH = 1000.0;
  req.position = ScrollAlignPosition::Top;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 2500.0, 0.1);
}

TEST(ListLayout, Cat18_ScrollToIndex_Center) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  layout.computeSections({makeParams(100, 100.0)});

  ScrollTargetRequest req;
  req.key = "item-0-50";
  req.viewportH = 1000.0;
  req.position = ScrollAlignPosition::Center;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 4550.0, 0.1);
}

TEST(ListLayout, Cat18_ScrollToIndex_Bottom) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  layout.computeSections({makeParams(100, 100.0)});

  ScrollTargetRequest req;
  req.key = "item-0-50";
  req.viewportH = 1000.0;
  req.position = ScrollAlignPosition::Bottom;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 4100.0, 0.1);
}

TEST(ListLayout, Cat18_ScrollToIndex_Nearest) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  layout.computeSections({makeParams(100, 100.0)});

  ScrollTargetRequest req;
  req.key = "item-0-45";
  req.viewportH = 1000.0;
  req.curScroll = 4000.0;
  req.position = ScrollAlignPosition::Nearest;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 4000.0, 0.1);
}

TEST(ListLayout, Cat18_FarEndEstimatedJump) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  // 10,000 items with estimated height 50.0
  layout.computeSections({makeParams(10000, 50.0)});

  auto attr = cache->getAttributes("item-0-9000");
  ASSERT_TRUE(attr.has_value());

  // 9000 * 50 = 450,000
  EXPECT_NEAR(attr->frame.y, 450000.0, 0.1) << "Layout engine must calculate far-end Y position instantly via estimates";

  ScrollTargetRequest req;
  req.key = "item-0-9000";
  req.viewportH = 1000.0;
  req.position = ScrollAlignPosition::Top;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 450000.0, 0.1);
}

TEST(ListLayout, Cat18_OutOfBoundsTargetClamping) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);
  layout.computeSections({makeParams(100, 50.0)});

  ScrollTargetRequest req;
  req.key = "item-0-99";
  req.viewportH = 1000.0;
  req.position = ScrollAlignPosition::Top;
  req.curScroll = 15000.0;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 4000.0, 0.1);
}

TEST(ListLayout, Cat18_HeaderOffsetScrollAlignment) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0);
  auto p1 = makeParams(5, 100.0);
  p1.headerHeight = 50.0;
  layout.computeSections({p0, p1});

  ScrollTargetRequest req;
  req.key = "item-1-header";
  req.viewportH = 400.0;
  req.position = ScrollAlignPosition::Top;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 200.0, 0.1);
}

TEST(ListLayout, Cat20_5_LeadPinSectionHeader) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0);
  auto p1 = makeParams(5, 100.0);
  p1.headerHeight = 50.0;
  layout.computeSections({p0, p1});

  ScrollTargetRequest req;
  req.key = "item-1-0";
  req.viewportH = 400.0;
  req.leadPin = true;
  req.position = ScrollAlignPosition::Top;
  auto target = computeScrollTargetPrimary(*cache, req);
  ASSERT_TRUE(target.has_value());
  EXPECT_NEAR(*target, 200.0, 0.1) << "leadPin scrolls to section header top, not item top";
}


//MARK: Category 19: Partial Invalidation & Flat Index Mapping

TEST(ListLayout, Cat19_InvalidateFrom_ItemKey) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(5, 100.0);
  layout.computeSections({p});

  // Items 0..4 sit at Y = 0, 100, 200, 300, 400
  EXPECT_NEAR(getY(*cache, 0, 2), 200.0, 0.1);

  // Invalidate from item-0-2 onward with new itemHeight estimate = 150.0
  auto p2 = makeParams(5, 150.0);
  layout.invalidateFrom("item-0-2", p2);

  // Items 0 and 1 must remain untouched at Y = 0 and Y = 100
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 100.0, 0.1);

  // Items 2, 3, 4 reflow from Y=200 with 150px heights -> 200, 350, 500
  EXPECT_NEAR(getY(*cache, 0, 2), 200.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 3), 350.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 4), 500.0, 0.1);
}

TEST(ListLayout, Cat19_InvalidateSectionsFrom) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0); // Sec 0: Y = 0, 100
  auto p1 = makeParams(2, 100.0); // Sec 1: Y = 200, 300
  layout.computeSections({p0, p1});

  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 1, 0), 200.0, 0.1);

  // Re-compute Section 1 with 150px item heights via invalidateSectionsFrom
  auto p1_new = makeParams(2, 150.0);
  p1_new.section = 1;
  layout.invalidateSectionsFrom(1, {p0, p1_new});

  // Section 0 remains untouched
  EXPECT_NEAR(getY(*cache, 0, 0), 0.0, 0.1);
  EXPECT_NEAR(getY(*cache, 0, 1), 100.0, 0.1);

  // Section 1 starts at 200, items sit at Y = 200, 350
  EXPECT_NEAR(getY(*cache, 1, 0), 200.0, 0.1);
  EXPECT_NEAR(getY(*cache, 1, 1), 350.0, 0.1);
}

TEST(ListLayout, Cat19_SectionBackgroundVerticalInsets) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p = makeParams(2, 100.0, 0.0); // Items at [0, 100], [100, 200]. Section height = 200
  p.emitSectionBackground = true;
  p.sectionBackgroundInsetTop = 10.0;
  p.sectionBackgroundInsetBottom = 20.0;
  layout.computeSections({p});

  auto bg = cache->getAttributes("decoration-0-sectionBackground");
  ASSERT_TRUE(bg.has_value());

  // y = 0 + insetTop = 10.0
  EXPECT_NEAR(bg->frame.y, 10.0, 0.1);
  // height = 200 - insetTop(10) - insetBottom(20) = 170.0
  EXPECT_NEAR(bg->frame.height, 170.0, 0.1);
}

TEST(ListLayout, Cat19_FlatIndexRangeMapping) {
  auto cache = std::make_shared<rncv::LayoutCache>();
  rncv::ListLayout layout(cache);

  auto p0 = makeParams(2, 100.0); // 2 items
  p0.headerHeight = 50.0;
  p0.footerHeight = 30.0;
  p0.headerFlatIndex = 0;
  p0.flatIndexBase = 1;   // Item 0 -> flatIndex 1, Item 1 -> flatIndex 2
  p0.footerFlatIndex = 3;

  layout.computeSections({p0});

  auto hdr = cache->getAttributes("item-0-header");
  auto item0 = cache->getAttributes("item-0-0");
  auto ftr = cache->getAttributes("item-0-footer");

  ASSERT_TRUE(hdr.has_value());
  ASSERT_TRUE(item0.has_value());
  ASSERT_TRUE(ftr.has_value());

  EXPECT_EQ(hdr->flatIndex, 0);
  EXPECT_EQ(item0->flatIndex, 1);
  EXPECT_EQ(ftr->flatIndex, 3);
}
