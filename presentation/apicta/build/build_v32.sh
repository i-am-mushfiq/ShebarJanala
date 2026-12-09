# v3.2 = v3.1 plus every slide cut in v3.0, unchanged, after the appendix.
# Usage (from presentation/apicta): sh build/build_v32.sh
set -e
KEEP_CUT=_v30_keepcut.pptx python build/patch_v30.py
V31_SRC=_v30_keepcut.pptx V31_OUT="Nagorik-Shathi-APICTA-2026 v3.2.pptx" python build/patch_v31.py
rm -f _v30_keepcut.pptx
