# OLVX File Format Specification

Version 1.0 · [한국어](./SPECIFICATION.md)

| | |
| --- | --- |
| File extension | `.olvx` |
| Media type | `application/vnd.olivepen.olvx+zip` |
| Container | ZIP |
| Body | XHTML (UTF-8) |

OLVX is the document format of [OlivePen](https://aineolab.kr/store/olivepen), a desktop document editor.

## 1. Reading a file

1. Open the `.olvx` file as a ZIP archive.
2. Check that the `mimetype` entry is `application/vnd.olivepen.olvx+zip`.
3. If `META-INF/encryption.xml` exists, the document is [encrypted](#6-encrypted-documents). Decrypt it as described in section 6, then start again from step 1 with the result.
4. Check the format version in `META-INF/manifest.xml`. Do not open files whose major version is greater than `1`.
5. Read the title from `meta.xml` and the body from `content.xhtml`.

To extract only the body of an unencrypted document, `content.xhtml` can be read directly.

```python
import zipfile

with zipfile.ZipFile("document.olvx") as z:
    print(z.read("content.xhtml").decode("utf-8"))
```

## 2. Package

| Path | Required | Content |
| --- | --- | --- |
| `mimetype` | Yes | Media type. First entry in the ZIP, stored without compression |
| `META-INF/manifest.xml` | Yes | Format version, generator, list of entries |
| `meta.xml` | Yes | Title, dates, page setup |
| `content.xhtml` | Yes | Body |
| `styles.xml` | | Styles used by the document |
| `attachments/` | | Images and attached files |
| `history/updates.bin` | | Edit history |
| `source/` | | Original file, if the document was imported from another format |
| `preview.png` | | Preview image |

Readers must ignore entries not defined in this specification, and must preserve them when writing the file back.

`mimetype` must be the first entry, stored without compression and without an extra field. The file then starts with `50 4B 03 04` and the media type is at offset 38, so the format can be detected without decompressing anything.

## 3. `META-INF/manifest.xml`

```xml
<manifest xmlns="urn:olivepen:olvx:manifest" format="olvx" version="1.0" generator="OlivePen 1.0.0">
  <item path="meta.xml" media-type="application/xml"/>
  <item path="content.xhtml" media-type="application/xhtml+xml"/>
</manifest>
```

`version` is `major.minor`. Files with major version `1` must be readable regardless of the minor version. Entries and attributes added in a later minor version are handled by the preservation rules in sections 2 and 5.

## 4. `meta.xml`

```xml
<meta xmlns="urn:olivepen:olvx:meta"
      xmlns:dc="http://purl.org/dc/elements/1.1/"
      xmlns:dcterms="http://purl.org/dc/terms/">
  <dc:identifier>d260a8dm1h7hd50mn</dc:identifier>
  <dc:title>Weekly notes</dc:title>
  <dc:language>ko-KR</dc:language>
  <dcterms:created>2027-01-01T00:00:00.000Z</dcterms:created>
  <dcterms:modified>2027-01-01T00:00:00.000Z</dcterms:modified>
  <page size="A4" width="210" height="297" orientation="portrait">
    <margins unit="mm" top="20" right="25" bottom="20" left="25"/>
  </page>
</meta>
```

- Document metadata uses [Dublin Core](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) elements.
- Dates must be in UTC and include milliseconds.
- `width` and `height` are the portrait dimensions in millimetres. `size` is the paper name. If `size` does not match `width` and `height`, `width` and `height` must take precedence.
- Headers and footers (`<header-footer>`) and document properties (`<properties>`) may also be present.

## 5. `content.xhtml`

The root element is `<html xmlns="http://www.w3.org/1999/xhtml">` and the content is inside `<body>`. A DOCTYPE must not be used.

`dc:title` in `meta.xml` is the authoritative title. The `<title>` element in `content.xhtml` must hold the same value.

Unsupported block elements, and unsupported attributes on blocks, must be preserved when the document is saved again.

### 5.1 Blocks

| Block | Markup |
| --- | --- |
| Paragraph | `<p>` |
| Subheading | `<p data-olv-role="subhead">` |
| Heading 1–4 | `<h1>` to `<h4>` |
| List | `<ul>`, `<ol>`, `<li>` |
| Checklist | `<ul data-olv-list="check">`, `<li data-olv-checked="true">` |
| Quote | `<blockquote>` |
| Table | `<table>`, `<tr>`, `<th>`, `<td>`, with `colspan` and `rowspan` |
| Image | `<figure>`, `<img>`, `<figcaption>` |
| Code | `<pre><code class="language-python">` |
| Divider | `<hr/>` |
| Page break | `<hr class="olv-page-break"/>` |
| Table of contents | `<nav class="olv-toc"/>`. Empty; build it from the headings |
| Callout | `<aside class="olv-callout" data-olv-kind="info">`. Kinds: `info`, `tip`, `caution`, `important` |
| Sticky note | `<aside class="olv-sticky" data-olv-color="yellow">` |
| Side-by-side columns | `<div class="olv-column">` inside `<div class="olv-columns">` |
| Text columns | `<section class="olv-multicol" data-olv-count="2">` |

List items, table cells, quotes, callouts, sticky notes and columns can contain other blocks. For example, a table cell is `<td><p>text</p></td>`.

Block `id` values must be unique within a document.

### 5.2 Text and links

| Content | Markup |
| --- | --- |
| Bold, italic, underline, strikethrough | `<strong>`, `<em>`, `<u>`, `<s>` |
| Color, size, font, letter spacing | `<span data-olv-color="#rrggbb" data-olv-size="12" data-olv-font="name" data-olv-letter="-5">` |
| Highlight | `<mark data-olv-color="#rrggbb">` |
| Web link | `<a href="https://…">`. Only `http`, `https` and `mailto` |
| Link to another document | `<a class="olv-doc-link" data-olv-doc="document ID">` |
| Line break | `<br/>` |
| Footnote, endnote | `<span class="olv-note" data-olv-kind="foot">`, `data-olv-kind="end"` |
| Inline image | `<img data-olv-place="char">` |

- Font size is in points. Letter spacing is a percentage of the font size.
- The text of a footnote or endnote is stored inside the `<span>`, without a number. Notes are numbered in document order, with footnotes and endnotes counted separately. When extracting text, notes must be kept separate from the surrounding sentence.

### 5.3 Images

`src` has one of two forms. External image URLs must not be used.

- `attachments/…`: an image file in the package
- `sticker:…`: a sticker built into OlivePen. The image data is not included in the package. Implementations that cannot display the sticker must use the `alt` text.

Size and appearance are stored in the following attributes. The original image data must not be modified.

| Attribute | Value |
| --- | --- |
| `data-olv-width`, `data-olv-height` | Displayed size in points, after all transformations below |
| `data-olv-crop` | Percentages to remove from the left, top, right and bottom, separated by spaces. Opposite sides add up to 95 or less |
| `data-olv-flip` | `h` (horizontal), `v` (vertical), `hv` |
| `data-olv-rotate` | Clockwise rotation: `90`, `180`, `270` |
| `data-olv-bright`, `data-olv-contrast` | Brightness and contrast, integers from -100 to 100 |
| `data-olv-border` | Border width in points, greater than 0 and up to 20 |
| `data-olv-radius` | Corner radius in points, greater than 0 and up to 500 |

Transformations must be applied in the order crop, flip, rotate. If an attribute is missing or its value is out of range, that transformation must not be applied.

### 5.4 Table formulas

Cells with a formula have a `data-olv-formula` attribute. The last result must be stored as the text of the cell. When displaying the document, implementations may use the cell text without evaluating the formula.

```xml
<td data-olv-formula="sum(above)"><p>1,250</p></td>
```

Formulas are made up of the following.

| Element | Notation |
| --- | --- |
| Operators | `+`, `-`, `*`, `/`, parentheses |
| Numbers | `10`, `0.5`, `10%` |
| Cell | `B5`. Columns `A`–`ZZ`, rows `1`–`999` |
| Range | `A1:B3`, `above` (cells above in the same column), `left` (cells to the left in the same row) |
| Aggregates | `sum`, `avg`, `count`, `max`, `min`, `product` |
| Rounding | `round`, `rounddown`, `roundup`. Example: `round(B5/3,2)` |

If a formula cannot be interpreted, the cell text and the attribute must be kept unchanged.

## 6. Encrypted documents

An encrypted OLVX package has exactly three entries.

| Path | Content |
| --- | --- |
| `mimetype` | Same as in a normal document |
| `META-INF/encryption.xml` | Key derivation parameters and cipher |
| `sealed.bin` | The entire OLVX package, encrypted |

```xml
<encryption xmlns="urn:olivepen:olvx:encryption" version="1">
  <kdf algorithm="argon2id" memory="65536" iterations="3" parallelism="1" salt="…"/>
  <cipher algorithm="xchacha20poly1305" nonce="…"/>
  <document id="…"/>
</encryption>
```

1. Normalize the password to Unicode NFC and encode it as UTF-8.
2. Derive a 32-byte key with Argon2id (version 0x13). `memory` is in KiB and `salt` is a 16-byte value in hex.
3. Decrypt `sealed.bin` with XChaCha20-Poly1305. `nonce` is a 24-byte value in hex. The associated data is the 22-byte ASCII string `olivepen-olvx-sealed-1`.

The result is a normal OLVX file. The title and images are encrypted as well. A document cannot be recovered without its password.

## 7. Security and validation

OLVX has no scripts or macros. When processing untrusted files, implementations must:

- Limit the decompressed size.
- Reject entries whose path is absolute or contains `..`.
- Reject XML that contains a DOCTYPE.
- Keep only allowed elements and attributes when displaying the body in a web page.
- Check that the Argon2id parameters are within limits before deriving a key.

OlivePen applies the following limits. Other implementations may use lower values.

| Item | Limit |
| --- | --- |
| Body | 64 MiB |
| Single entry | 512 MiB |
| Total size | 2 GiB |
| Number of entries | 10,000 |
| Argon2id memory | 8–256 MiB |
| Argon2id iterations | 1–10 |
| Argon2id parallelism | 1–4 |
