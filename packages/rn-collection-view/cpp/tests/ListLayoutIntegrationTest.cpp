/**
 * ListLayoutIntegrationTest.cpp — Cross-component integration tests.
 *
 * Case matrix: cpp/tests/LIST_LAYOUT_SPEC.md (Cat 21.2)
 * Catalog:     cpp/tests/TEST_CATALOG.md
 * Manual QA:   example/screens/comparison/VLIST_MANUAL_TESTS.md
 *
 * Exercises ListLayout + LayoutCache MVC protocol in production order:
 *   snapshotAnchor → computeSections → applyMeasurements → computeCorrection
 */

#include <gtest/gtest.h>
#include "LayoutCache.h"
#include "layouts/ListLayout.h"

using namespace rncv;

static ListLayoutParams makeParams(int itemCount, double itemHeight = 50.0) {
  ListLayoutParams p;
  p.itemCount   = itemCount;
  p.itemHeight  = itemHeight;
  p.itemSpacing = 0.0;
  p.viewportWidth = 390.0;
  return p;
}

static void markMeasured(ListLayout& layout, LayoutCache& cache, const std::string& key,
                         double oldH, double newH) {
  MeasurementDelta d{key, 0, oldH, newH, MeasurementAxis::Height};
  layout.applyMeasurements({d}, cache);
}

TEST(ListLayoutIntegration, PostYogaPrepend_EstimateOnlyCorrection) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  cache->setMVCEnabled(true);

  std::vector<std::string> keys;
  for (int i = 0; i < 10; ++i) keys.push_back("id" + std::to_string(i));

  auto p1 = makeParams(10, 50.0);
  p1.keys = keys;
  layout.computeSections({p1});
  for (const auto& k : keys) {
    markMeasured(layout, *cache, k, 50.0, 50.0);
  }

  cache->setScrollOffset(0.0, 200.0, 0.0);
  cache->snapshotAnchor();

  std::vector<std::string> prepended;
  for (int i = 0; i < 3; ++i) prepended.push_back("new" + std::to_string(i));
  prepended.insert(prepended.end(), keys.begin(), keys.end());

  auto p2 = makeParams(static_cast<int>(prepended.size()), 50.0);
  p2.keys = prepended;
  layout.computeSections({p2});

  const double correction = cache->computeCorrection();
  EXPECT_NEAR(correction, 150.0, 0.1) << "3 prepended × 50px estimate before Yoga";
  EXPECT_NEAR(cache->consumePendingScrollTarget(), 350.0, 0.1);
}

TEST(ListLayoutIntegration, PostYogaPrepend_MeasuredNewItemsCorrection) {
  auto cache = std::make_shared<LayoutCache>();
  ListLayout layout(cache);
  cache->setMVCEnabled(true);

  std::vector<std::string> keys;
  for (int i = 0; i < 10; ++i) keys.push_back("id" + std::to_string(i));

  auto p1 = makeParams(10, 50.0);
  p1.keys = keys;
  layout.computeSections({p1});
  for (const auto& k : keys) {
    markMeasured(layout, *cache, k, 50.0, 50.0);
  }

  cache->setScrollOffset(0.0, 200.0, 0.0);
  cache->snapshotAnchor();

  std::vector<std::string> prepended;
  for (int i = 0; i < 3; ++i) prepended.push_back("new" + std::to_string(i));
  prepended.insert(prepended.end(), keys.begin(), keys.end());

  auto p2 = makeParams(static_cast<int>(prepended.size()), 50.0);
  p2.keys = prepended;
  layout.computeSections({p2});

  // Post-Yoga: prepended rows measure taller than estimate (+30 each, cascaded).
  markMeasured(layout, *cache, "new0", 50.0, 80.0);
  markMeasured(layout, *cache, "new1", 50.0, 80.0);
  markMeasured(layout, *cache, "new2", 50.0, 80.0);

  const double correction = cache->computeCorrection();
  EXPECT_NEAR(correction, 240.0, 0.1) << "150px prepend + 90px measure cascade on new rows";
  EXPECT_NEAR(cache->consumePendingScrollTarget(), 440.0, 0.1);
}
