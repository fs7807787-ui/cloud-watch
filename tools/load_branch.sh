#!/usr/bin/env bash
# 從分支取出之前的紀錄：bash tools/load_branch.sh 分支 檔名 存到哪裡
# 讀到 → 成功；分支真的不存在（第一次執行）→ 成功；
# 分支在但讀不到（GitHub 暫時連不上）→ 失敗，而且不會留下「可以存回」的標記，
# 這樣存回的步驟就不會用舊檔蓋掉之前的紀錄。
set -u
br="$1"; file="$2"; dest="$3"
mark="${RUNNER_TEMP:-/tmp}/loaded-$br"
mkdir -p "$(dirname "$dest")"
for i in 1 2 3; do
  if timeout 90 git fetch -q --depth=1 origin "$br" 2>/dev/null && git show "FETCH_HEAD:$file" > "$dest.tmp" && [ -s "$dest.tmp" ]; then
    mv "$dest.tmp" "$dest"; touch "$mark"; echo "讀到 $br 分支的紀錄"; exit 0
  fi
  echo "第 $i 次讀 $br 分支失敗，10 秒後重試"; sleep 10
done
rm -f "$dest.tmp"
if out=$(timeout 60 git ls-remote --heads origin "$br") && [ -z "$out" ]; then
  touch "$mark"; echo "$br 分支不存在，第一次執行"; exit 0
fi
echo "::error::讀不到 $br 分支的紀錄，這次不執行也不存回，避免蓋掉之前的紀錄"
exit 1
