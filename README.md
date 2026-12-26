# Rendset website

The bilingual Rendset product website and user guides live at
[GitHub Pages](https://hungchihsueh.github.io/rendset-site/). The public download status is documented on the site.

This repository publishes static HTML from the repository root on `main`.
Edit `site-source/pages.json`, then run `python3 site-source/build.py` and commit the generated HTML with the source. CSS, optional browser-only documentation search, and approved synthetic App captures live under `assets/`. The website has no package installation or external asset calls.

The Orbit artwork was made for Rendset using procedural geometry, materials and studio lights. The scene source is `site-source/render-art.py` and can be rendered in Blender background mode. The product screenshot and WebP, AVIF and JPEG examples are derived from genuine Rendset runs with that synthetic material.
