# DigitalDealDude

A Shopify Online Store 2.0 theme for **DigitalDealDude**. The theme is designed around the `@digitaldealdude` brand and reads products, prices, variants, and product images directly from the connected Shopify catalog.

## Theme contents

- Editable homepage hero, featured collection, store benefits, and newsletter signup
- Collection and product templates, including variant selection and Shopify cart forms
- Modern collection and search listings with Shopify-native facets, price filtering, sorting, active filter chips, responsive catalog cards, second-image hover, and quick add
- Cart, content page, and 404 templates
- Responsive styling with mobile navigation and accessible form labels
- Theme settings for the wordmark and core brand colors

## Digital product downloads

Original, ready-to-upload product bundles are generated in `products/downloads/`:

- The Creator's Toolkit: editable project, publishing calendar, and idea-backlog CSVs plus a printable project workbook
- Studio Sounds Vol. 01: five original loop-ready stereo WAV tracks, loop notes, and usage license
- The Good Brand Guide: a printable brand-positioning and messaging workbook
- Focus Flow Kit: editable focus-mode presets in JSON, a printable planner, and a weekly tracker CSV

See [`products/DOWNLOADS.md`](products/DOWNLOADS.md) for the catalog and [`products/generate_downloads.py`](products/generate_downloads.py) to rebuild the ZIPs. The `products/` folder is excluded from theme uploads; attach each generated ZIP to its matching Shopify digital product separately.

## Upload to Shopify

The ready-to-upload theme archive is `digitaldealdude-shopify-theme.zip`. In Shopify Admin, open **Online Store → Themes → Add theme → Upload zip file** and choose that archive. The theme will be added to the theme library; preview it there before publishing. The same theme can also be previewed and uploaded with Shopify CLI:

```sh
shopify theme check
shopify theme dev --store digitaldealdude.myshopify.com
shopify theme push --store digitaldealdude.myshopify.com --unpublished
```

In Shopify Admin, select the uploaded theme and publish it when the store catalog, checkout, legal pages, and digital delivery are ready. The theme does not create products or configure payment/digital-delivery services; it displays products and images already in Shopify.
