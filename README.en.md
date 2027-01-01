# OLVX

[한국어](./README.md)

`.olvx` is the document format of [OlivePen](https://aineolab.kr/store/olivepen), a desktop document editor. An `.olvx` file is a ZIP archive containing an XHTML document and its images, so it can be read without OlivePen.

This repository contains the format specification, example code, and sample files. To view a file without writing code, use the [web viewer](https://aineolab.kr/olvx).

## Quick start

The body can be extracted with the Python standard library.

```python
import zipfile

with zipfile.ZipFile("samples/sample.olvx") as z:
    print(z.read("content.xhtml").decode("utf-8"))
```

To convert a document to Markdown, run the example script. No additional packages are required.

```bash
python3 examples/read_olvx.py samples/sample.olvx
```

Images are referenced by their `attachments/` path. Extract the image files from the ZIP archive separately.

```bash
unzip samples/sample.olvx 'attachments/*'
```

The JavaScript example prints the XHTML body without modification. It uses [fflate](https://github.com/101arrowz/fflate) to decompress the file.

```bash
npm install fflate
node examples/read_olvx.mjs samples/sample.olvx
```

## File structure

```text
document.olvx
├── mimetype                 application/vnd.olivepen.olvx+zip
├── META-INF/manifest.xml    format version, list of entries
├── meta.xml                 title, dates, page setup
├── content.xhtml            body
└── attachments/             images and attached files
```

The body uses standard HTML elements such as `<h1>`, `<p>`, and `<table>`. OlivePen-specific features are expressed with `data-olv-*` attributes and `olv-*` classes. The text remains readable even if these attributes and classes are ignored.

See the [format specification](./SPECIFICATION.en.md) for the full list of elements and attributes.

## Samples

| File | Content |
| --- | --- |
| [`sample.olvx`](./samples/sample.olvx) | A document with an image, a table, a checklist, and a footnote |
| [`sample.md`](./samples/sample.md) | `sample.olvx` converted with the Python example. Its image is in `samples/attachments/` |
| [`sample-locked.olvx`](./samples/sample-locked.olvx) | An encrypted document for testing decryption. Password: `olive1234` |

## Limitations

- The examples only read `.olvx` files. They cannot open encrypted documents.
- Text color, merged cells, and sticky note formatting are lost when converting to Markdown.

If a file does not conform to the specification or the examples cannot read it, open an issue. Do not attach personal documents. Instead, attach a minimal file that reproduces the issue.

## License

The specification, example code, and sample files are available under the [MIT License](./LICENSE). The OlivePen application is not covered by this license.
