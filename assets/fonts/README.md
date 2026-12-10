# Fonts

Every font is served from this site, so visitors' browsers make no request to a
font CDN. All are licensed under the SIL Open Font License 1.1.

## Fraunces and Inter (Latin)

| File | Source | Axes | License |
| --- | --- | --- | --- |
| `Fraunces-latin.woff2` | `@fontsource-variable/fraunces@5.3.1`, `files/fraunces-latin-opsz-normal.woff2` | wght, opsz | `LICENSE-Fraunces.txt` |
| `Inter-latin.woff2` | `@fontsource-variable/inter@5.3.1`, `files/inter-latin-wght-normal.woff2` | wght | `LICENSE-Inter.txt` |

Both cover the Basic Latin and Latin-1 range only, which is all the English
pages use. Neither license has a Reserved Font Name, so the family names are
kept. To update, download the same files from
`https://cdn.jsdelivr.net/npm/@fontsource-variable/<family>@<version>/files/`.

## Elowa KR (Korean)

`ElowaKR-subset.woff2` is a subset of **Pretendard Variable 1.3.9** by Kil
Hyung-jin (https://github.com/orioncactus/pretendard), licensed under the SIL
Open Font License 1.1 (`LICENSE-Pretendard.txt`). Because "Pretendard" is a
Reserved Font Name under that license, the subset is renamed "Elowa KR".

It keeps the 2,350 common Hangul syllables (KS X 1001), compatibility jamo,
Latin-1, and common punctuation, at weights 100–900. Characters outside it fall
back to the system font. It is used for Korean pages only (`:lang(ko)`).

Rebuild from the release zip (`web/variable/woff2/PretendardVariable.woff2`)
with fontTools: `pyftsubset … --text-file=<chars> --layout-features='*'
--flavor=woff2`, then rename the name-table entries.
