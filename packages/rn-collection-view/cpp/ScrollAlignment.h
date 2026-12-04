#pragma once

#include "LayoutCache.h"
#include <optional>
#include <string>

namespace rncv {

enum class ScrollAlignPosition { Top, Center, Bottom, Nearest };

struct ScrollTargetRequest {
  std::string key;
  bool horizontal = false;
  double viewportW = 0.0;
  double viewportH = 0.0;
  bool leadPin = false;
  bool trailPin = false;
  ScrollAlignPosition position = ScrollAlignPosition::Top;
  double curScroll = 0.0;
};

/** Shared scroll-target math (CollectionViewModule::doScrollToKey). */
std::optional<double> computeScrollTargetPrimary(
    const LayoutCache& cache,
    const ScrollTargetRequest& req);

} // namespace rncv
