#!/bin/sh
# Pruebas del código fuente en ambas ediciones (Node 20+, Python 3.9+).
cd "$(dirname "$0")/DESARROLLO" || exit 1
rc=0
for e in NexaVision NexaVision-Lite; do
  echo "== $e"
  (cd "$e/01_CODIGO_FUENTE/Desktop" &&
   node --test pruebas/performance.test.mjs pruebas/anatomia.mjs pruebas/vision-extra.mjs pruebas/movimiento.mjs pruebas/mobile.test.mjs pruebas/realtime.test.mjs pruebas/trail.test.mjs pruebas/app-realtime.test.mjs pruebas/editions.test.mjs pruebas/slow.test.mjs pruebas/lifecycle.test.mjs pruebas/timeout.test.mjs pruebas/slow-mode.test.mjs pruebas/slow-app.test.mjs pruebas/trail-gap.test.mjs &&
   node test_rules.mjs && python3 -m unittest test_calidad test_manos) || rc=1
done
exit $rc
