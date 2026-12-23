#!/usr/bin/env bash
# Pull recorder pool files from paper-log into the scratch dir /tmp/of/data (needs gh + pyarrow).
set -euo pipefail
mkdir -p /tmp/of/data/{live,live_l1} /tmp/of/work
for k in live live_l1; do
  for f in $(gh api "repos/apoc101/trading-bot-ibkr/contents/server/orderflow_pool/$k?ref=paper-log" --jq '.[].name'); do
    [ "$f" = "2026-12-08.parquet" ] && continue   # 8 Dec = IEX-only, unusable
    [ -s /tmp/of/data/$k/$f ] || gh api "repos/apoc101/trading-bot-ibkr/contents/server/orderflow_pool/$k/$f?ref=paper-log" -H "Accept: application/vnd.github.raw" > /tmp/of/data/$k/$f
  done
done
gh api "repos/apoc101/trading-bot-ibkr/contents/server/orderflow_pool/spread_bands.json?ref=paper-log" -H "Accept: application/vnd.github.raw" > /tmp/of/data/spread_bands.json
