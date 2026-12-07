#!/usr/bin/env bash
# فحص الموقع الحي فقط، بدون دفع.
exec bash "$(dirname "$0")/publish.sh" --verify-only
