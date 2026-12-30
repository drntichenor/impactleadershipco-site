# impactleadershipco-site

The website for Impact Leadership Co. (impactleadershipco.com), served by GitHub Pages from the `docs/` folder.

## How it is laid out

- `src/pages/` holds one file per page: home, about, contact.
- `src/site.css` holds the design. `src/site.js` runs the contact form.
- `src/assets/` holds the logo mark files.
- `src/form-key.txt` holds the Web3Forms access key. It is public by design and only says which inbox receives messages.
- `build.py` turns `src/` into the published site in `docs/`.

## How to change the site

1. Edit a file in `src/`.
2. Run `python3 build.py`.
3. Commit and push to `main`. The live site updates in a minute or two.

Notes written for Nathan inside the pages (`Draft` tags and `To add` boxes) show only in the private preview and are removed from `docs/`.

## Domain

`DOMAIN_LIVE` in `build.py` is `True`: the build writes `docs/CNAME` (impactleadershipco.com) and lets search engines list the site. Set it to `False` to go back to the GitHub test address.
