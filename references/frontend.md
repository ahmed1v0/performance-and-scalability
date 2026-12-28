# Frontend and mobile performance (01–08)

Measure user-visible startup, LCP/INP/CLS where applicable, interactions, resource bytes, network waterfall, request count, rendering/commit duration, memory and mobile frame jank. Exercise slow networks, low-end devices, large datasets and empty/error states. Use DevTools, framework profilers or native mobile tooling; distinguish lab tests from field data.

## 01 — Skeleton loading
**Detect:** repeated full-screen spinners, layout shifts or blank screens during predictable loads. **Act:** show meaningful, accessible placeholders matching final layout geometry; retain usable content during background refresh, handle error/empty/retry, and honor reduced motion. Use progress indicators for actual operations with meaningful progress. Skeletons improve perceived performance, not actual service latency. **Verify:** compare layout stability, interaction time, visual state and accessibility on slow responses; prevent indefinite loading.

## 02 — Deduplicate identical API requests
**Detect:** parallel identical fetches from component mounts, route changes or effects; network waterfall and server trace confirm duplication. **Act:** centralize request lifecycle via existing query/cache client or single-flight keyed by method, normalized parameters, authorization/tenant scope and relevant headers. Share inflight reads; cancel stale consumers safely without canceling active consumers. Retry only as policy permits; never deduplicate distinct writes or cross user/tenant boundaries. **Verify:** concurrent mounts/navigation produce one eligible request; failed/canceled requests can recover; cache invalidation and isolation tests pass.

## 03 — Lazy load and code split
**Detect:** large initial bundle, unused modules, heavy above-the-fold dependencies. **Act:** split feature/route bundles, lazy-load below-fold or rarely used modules, preload critical assets deliberately; keep essential content and keyboard navigation accessible. Avoid serial chunk waterfalls and unstable layouts. **Verify:** compare initial compressed bytes, request waterfall, interaction and route navigation; test chunk load failure and stale deployments.

## 04 — Optimize images and media
**Detect:** oversized image transfer, decoding overhead, missing dimensions or video loaded eagerly. **Act:** deliver suitable formats with responsive variants, compression and device-aware sizing, reserve dimensions, lazy-load offscreen imagery; prioritize actual LCP media, not everything. Cache versioned assets; preserve quality, constraints and alt text. **Verify:** compare transferred/decoded bytes, visual quality, LCP and CLS under representative devices; test fallback formats and limited networks.

## 05 — Virtualize large lists
**Detect:** DOM/widget count grows with total records, slow scrolling or memory use, expensive first render. **Act:** paginate data and window rendered rows where appropriate; preserve stable keys, overscan, variable height, focus, keyboard navigation, search and screen reader behavior. Prefer simple pagination for accessible tables if virtualization is not justified. **Verify:** scrolling/jank, memory, rendered count and selection behavior with realistic cardinality, filtering and resizing.

## 06 — Prevent unnecessary renders
**Detect:** profiler shows repeated expensive renders, broad subscriptions, unstable references or derived state loops. **Act:** localize state, narrow selectors/subscriptions, keep stable keys, avoid repeated computations; memoize only measured expensive or unstable work. Do not use memoization to cover incorrect effects; balance cache memory and complexity. **Verify:** compare render/commit count and duration, responsiveness and correctness under updates; test stale closures and state changes.

## 07 — Client-side caching
**Detect:** repeat downloads/refetches, navigation lag, stale data inconsistencies. **Act:** reuse existing client cache, scope keys to identity, tenant, locale, permissions and query params; select freshness/TTL, invalidation on writes and refetch behavior per data type. Respect HTTP caching directives and private/no-store constraints; clear sensitive state on logout and identity changes. Offline persistence is opt-in for sensitive data. **Verify:** cache hits, bytes and latency improve; writes, auth changes, freshness, logout and failure recovery behave correctly.

## 08 — Debounce search and input requests
**Detect:** network calls per keystroke or repeated filtering, out-of-order results. **Act:** debounce search or coalesce events with a measured delay; throttle continuous events when periodic updates are needed; cancel or ignore stale requests using request identity; deliver latest query, clear/reset immediately where needed. Do not debounce correctness-sensitive submits or destructive actions blindly. **Verify:** rapid input, paste, cancellation, empty query, composition/IME input, navigation and errors; compare requests per interaction and time to useful result.
