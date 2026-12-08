#!/bin/sh
# 推到 staging。需要 STAGING_TOKEN，本机没有。
set -e
: "${STAGING_TOKEN:?STAGING_TOKEN 没设，跑不了}"
echo "deploying to staging"
