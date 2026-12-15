# Apollo Coffee website

A four-page website for **Apollo Coffee**, a neighbourhood café in George Town, Penang.
Plain HTML, CSS and a little JavaScript. No frameworks and nothing to install to view it.

> **Note:** the address, phone, email, social links, prices, reviews and team are sample
> content. Replace them before using this for a real business.

## Pages

| Page | What's on it |
|---|---|
| `index.html` | Hero, why Apollo, signature drinks, story, reviews, quick facts |
| `menu.html` | Full menu with prices and filter buttons |
| `about.html` | Story timeline, values and team |
| `contact.html` | Opening hours with "open now" badge, map, contact form and FAQ |

## View it

Open `index.html` in your browser, or run a local server from this folder:

```
python -m http.server 8000
```

Then go to <http://localhost:8000>.

## Update the content

All café details live at the top of **`build.py`**: name, address, phone, WhatsApp,
email, social links, opening hours, menu and prices, FAQ, and page titles.

1. Edit the `SETTINGS` section in `build.py`.
2. Run:

   ```
   python build.py
   ```

This writes the changes into all four pages and regenerates `sitemap.xml`, `robots.txt`,
`llms.txt` and `images/og-image.png` (the image needs Pillow: `pip install pillow`).

Only the parts between `<!-- build:NAME -->` and `<!-- /build:NAME -->` markers are
replaced. Edit the rest of each page, such as the story text, directly in the HTML.

Colours and fonts are set at the top of `css/style.css`.

## Publish with GitHub Pages

1. Push this repository to GitHub.
2. On GitHub, open **Settings → Pages**, set **Source** to *Deploy from a branch*,
   choose `main` and `/ (root)`, and save.
3. Your site will be live at `https://<your-username>.github.io/<repo-name>/`.
4. Set `"url"` in `build.py` to that address (or your own domain), run
   `python build.py`, and push again so the sitemap and link previews point to the right place.

**Own domain?** Add a file named `CNAME` containing just the domain (for example
`www.apollocoffee.my`) and follow GitHub's custom domain instructions.

## Contact form

The form checks its fields and shows a thank-you message, but doesn't send anything yet.
To receive messages, create a free form at [Formspree](https://formspree.io), then in
`contact.html` set the form's `action` to your Formspree address, add `method="POST"` and
remove `data-demo`.

## Search and AI visibility

- Every page has a title, description, canonical link and social preview tags.
- Structured data (schema.org) describes the café, menu, opening hours and FAQ.
- `sitemap.xml` and `robots.txt` help search engines find every page.
- `llms.txt` gives AI tools a plain-text summary of the café.

## Project structure

```
├── index.html, menu.html, about.html, contact.html
├── css/style.css        styles
├── js/main.js           mobile menu, menu filter, open-now badge, form, animations
├── images/og-image.png  link preview image (generated)
├── build.py             settings + builder
├── sitemap.xml, robots.txt, llms.txt   (generated)
└── .nojekyll            tells GitHub Pages to serve files as-is
```

## License

[MIT](LICENSE)
