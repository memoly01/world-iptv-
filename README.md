# WORLD IPTV — starter

A starter project for building public, legal-to-access IPTV playlists and a small web index.

## What this first version does
- Reads IPTV-Org's public channel and stream JSON datasets.
- Builds a test catalogue for 10 countries.
- Writes one master M3U, country playlists, and country/category playlists.
- Uses `group-title` values such as `Germany | National | Documentary`.
- Publishes generated files and a small website with GitHub Pages.
- Runs daily through GitHub Actions.

## Important limitations
- A URL responding successfully does **not** prove that a stream plays continuously or that you have redistribution rights.
- The starter does not automatically guess whether a channel is local, state, national, or internet-only. Those labels belong in `config/channel_overrides.json`; unknown channels stay `Unclassified`.
- The initial category assignment uses IPTV-Org channel metadata. Review it before relying on it.
- Adult/NSFW channels are excluded. Only add lawful, age-appropriate sources after a separate compliance review.
- GitHub Pages is static hosting. It cannot proxy streams or provide a live transcoding service.

## Test countries
Germany (de), Türkiye (tr), United States (us), United Kingdom (uk), France (fr),
Italy (it), Spain (es), Japan (jp), Brazil (br), Canada (ca).

## Run locally
Requires Python 3.11+; no third-party packages are required.

```bash
python scripts/build.py
```

Generated files are written to `public/`.

## Deploy
1. Create a **public** GitHub repository named `world-iptv`.
2. Upload the contents of this folder to the repository root.
3. In repository Settings → Pages, set Source to **GitHub Actions**.
4. Open Actions and run **Build playlists** once.
5. After successful deployment, your site is:
   `https://YOUR-USERNAME.github.io/world-iptv/`
6. The master M3U is:
   `https://YOUR-USERNAME.github.io/world-iptv/playlists/all.m3u`

GitHub Free supports Pages for public repositories. Review GitHub's current limits and acceptable-use rules before scaling.

## How to classify channels
Edit `config/channel_overrides.json` using channel IDs from `channels.json`.
Example:
```json
{
  "ExampleChannel.de": {
    "broadcast_type": "national",
    "content_categories": ["documentary"]
  }
}
```
Allowed broadcast types: `local`, `state`, `national`, `internet`, `unclassified`.
Allowed content categories: `cinema`, `documentary`, `kids`, `news`, `sports`, `music`, `education`, `entertainment`, `general`.

## Data sources
- https://github.com/iptv-org/iptv
- https://github.com/iptv-org/api
- https://iptv-org.github.io/api/channels.json
- https://iptv-org.github.io/api/streams.json

Respect source project terms, channel owners' rights, and local law. Do not use this project to bypass subscriptions, DRM, geo-restrictions, or access controls.
