#include "ScrollAlignment.h"

#include <algorithm>
#include <cmath>

namespace rncv {

namespace {

/** List layout keys: item-{section}-{index} → item-{section}-header */
std::optional<std::string> listHeaderKeyForItemKey(const std::string& key) {
  if (key.rfind("item-", 0) != 0) return std::nullopt;
  const size_t lastDash = key.rfind('-');
  if (lastDash == std::string::npos || lastDash <= 4) return std::nullopt;
  if (key.rfind('-', lastDash - 1) != 4) return std::nullopt;
  return key.substr(0, lastDash) + "-header";
}

std::optional<std::string> listFooterKeyForItemKey(const std::string& key) {
  if (key.rfind("item-", 0) != 0) return std::nullopt;
  const size_t lastDash = key.rfind('-');
  if (lastDash == std::string::npos || lastDash <= 4) return std::nullopt;
  if (key.rfind('-', lastDash - 1) != 4) return std::nullopt;
  return key.substr(0, lastDash) + "-footer";
}

} // namespace

std::optional<double> computeScrollTargetPrimary(
    const LayoutCache& cache,
    const ScrollTargetRequest& req) {
  auto attrsOpt = cache.getAttributes(req.key);
  if (!attrsOpt.has_value()) return std::nullopt;
  const auto& attrs = attrsOpt.value();

  double leadSz = 0.0;
  double trailSz = 0.0;
  if (req.leadPin || req.trailPin) {
    if (req.leadPin) {
      auto hdrKey = listHeaderKeyForItemKey(req.key);
      if (hdrKey) {
        auto h = cache.getAttributes(*hdrKey);
        if (h) leadSz = req.horizontal ? h->frame.width : h->frame.height;
      }
    }
    if (req.trailPin) {
      auto ftrKey = listFooterKeyForItemKey(req.key);
      if (ftrKey) {
        auto f = cache.getAttributes(*ftrKey);
        if (f) trailSz = req.horizontal ? f->frame.width : f->frame.height;
      }
    }
    // Compositional / masonry keys: section:item → section:header
    if (leadSz == 0.0 && trailSz == 0.0) {
      const auto colon = req.key.find(':');
      if (colon != std::string::npos) {
        const std::string pfx = req.key.substr(0, colon + 1);
        if (req.leadPin) {
          auto h = cache.getAttributes(pfx + "header");
          if (h) leadSz = req.horizontal ? h->frame.width : h->frame.height;
        }
        if (req.trailPin) {
          auto f = cache.getAttributes(pfx + "footer");
          if (f) trailSz = req.horizontal ? f->frame.width : f->frame.height;
        }
      }
    }
  }

  const double primary = req.horizontal ? attrs.frame.x : attrs.frame.y;
  const double dim     = req.horizontal ? attrs.frame.width : attrs.frame.height;
  const double vp      = req.horizontal ? req.viewportW : req.viewportH;

  double target = 0.0;
  switch (req.position) {
    case ScrollAlignPosition::Top:
      target = primary - leadSz;
      break;
    case ScrollAlignPosition::Bottom:
      target = primary - (vp - trailSz) + dim;
      break;
    case ScrollAlignPosition::Center:
      target = primary - leadSz - ((vp - leadSz - trailSz) - dim) / 2.0;
      break;
    case ScrollAlignPosition::Nearest: {
      const double visLead  = req.curScroll + leadSz;
      const double visTrail = req.curScroll + vp - trailSz;
      if (primary >= visLead && primary + dim <= visTrail) {
        return req.curScroll;
      }
      target = (primary < visLead)
          ? (primary - leadSz)
          : (primary - (vp - trailSz) + dim);
      break;
    }
  }

  auto sz = cache.getTotalContentSize();
  const double maxP = std::max(0.0, (req.horizontal ? sz.width : sz.height) - vp);
  return std::max(0.0, std::min(target, maxP));
}

} // namespace rncv
