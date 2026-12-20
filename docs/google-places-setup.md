# Optional discovery with Google Places

For normal no-billing use, skip workflow 0. For evaluation only, eligible users can use the [Maps Demo Key](https://developers.google.com/maps/demo-key) subject to the demo terms. Production use requires the appropriate billing and credentials. Enter a lead manually in Leads and follow the [one-contact check](setup-guide.md#one-contact-check).

1. Review your Google Cloud billing settings and quotas before enabling Places API (New). The text search requests rating, website and availability fields that can affect cost.
2. Restrict a dedicated API key to Places API (New). Use an IP restriction only if you have a stable outbound IP. Save the key in n8n as Header Auth with the header X-Goog-Api-Key.
3. Assign that credential to Search Google Maps. Connect Google Sheets and PostgreSQL. Configure NVIDIA on Ask NVIDIA with the Authorization header and a Bearer token. Local draft generation in A does not change the discovery provider.
4. Run the form manually for one business type and city. Set the limit to 1. The workflow skips closed businesses and those without an eligible HTTPS website.
5. Check the unapproved row in Leads. Ratings contribute up to 25 points, review volume 20, a website 5, current opening 10, improvement opportunity 10 and price tier 15. The default HOT threshold is 60. A strong model fit plus a hot score gives priority A.
6. Verify the email and context yourself. Discovery never establishes permission to contact someone. Set permission_basis and approved only after review.

If the same place produces no second result, inspect found_places. A claim can already exist even when no usable email was found.
