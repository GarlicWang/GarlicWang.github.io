# garlicwang.github.io

Personal site of Yu-Hsiang Wang. A single static page, no framework.

## How it works

`build.py` combines `template.html`, `style.css`, `site.js` and `papers.bib` into `index.html`.
On every push to the default branch, the GitHub Action in `.github/workflows/deploy.yml`
runs `build.py` and publishes `index.html` and `assets/` to the `gh-pages` branch,
which GitHub Pages serves.

## Updating

| To change | Edit |
| --- | --- |
| Papers, and which ones are selected | `papers.bib` (field reference at the top of the file) |
| Paper figures | put the file in `assets/pubs/`, then add `figure = {file-name.png}` to the paper in `papers.bib`. Images, GIFs and short `.mp4`/`.webm` loops work. The frame is 8:5 and the figure is fitted inside it without cropping |
| Bio, background, teaching, news and honors items | `template.html` |
| Show or hide News or Honors | `SHOW_NEWS` and `SHOW_HONORS` at the top of `build.py` |
| CV | replace `assets/pdf/CV.pdf` |
| Photo | replace `assets/img/shane.jpg` (4:5 portrait) |
| Colors, fonts, spacing | `style.css` (colors are the variables at the top) |

Do not edit `index.html` by hand; it is overwritten by the build.

## Preview before pushing

    python3 build.py        # rewrites index.html; Python 3 only, no packages
    open index.html         # macOS; or double-click the file

Then commit and push.

Visit statistics: https://garlicwang.goatcounter.com (GoatCounter; the script line is at the bottom of `template.html`).

Fonts: Bricolage Grotesque and IBM Plex Sans, both under the SIL Open Font License.
