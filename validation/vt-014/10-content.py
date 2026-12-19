#!/usr/bin/env python3
"""VT-014 (H-003-04), WP-2: the generator of the content of the reference workload.

usage: python3 -I -B validation/vt-014/10-content.py [--check]

Makes the files that the programs of the workload open (Handoff section 5,
WP-2, table), from the parameters below and from nothing else: no network, no
file of the host. The files and the archive are written to the work area
(.git-exclude/work/phase1/vt014-content/); they are not committed. The list of
the files with sizes and SHA-256 is written to evidence/content-manifest.txt,
which is committed. With --check the generator makes the files in a second
directory and compares the manifest (a second run gives the same bytes).

Two directories result, because the browser of the guest reads files below
~/Downloads only (its unveil rules, release ports tree, www/firefox-esr/files/
unveil.content) and the rest of the programs have no such rule:

  Downloads/workload/   text-1..4.html (and img/), script-1, script-2, video.html,
                        video.webm, document.pdf
  workload/             office/text-document.odt, office/spreadsheet.ods,
                        folder/ (1,000 files), edit/large.txt, sound.ogg

All of it is in one archive, content.tar (beside the directory) (names relative to the home
directory of the test account), which a job of the guest unpacks there.

Everything is deterministic: a fixed seed, sorted members, no time stamp. The
video and the sound come from ffmpeg of the host (the version is written to the
manifest): a different encoder version gives different bytes of the same
content, which the manifest shows.
"""

import hashlib
import io
import os
import random
import shutil
import subprocess
import sys
import tarfile
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
WORK = os.path.join(TOP, ".git-exclude", "work", "phase1", "vt014-content")
MANIFEST = os.path.join(HERE, "evidence", "content-manifest.txt")

# -- the parameters (the record states them) ------------------------------------------
SEED = 14
IMAGE_SIZE = (1280, 720)        # every image
IMAGE_QUALITY = 85              # JPEG
TEXT_PAGES = 4                  # four pages of text ...
IMAGES_PER_PAGE = 20            # ... with 20 images each
PARAGRAPHS_PER_PAGE = 40
WORDS_PER_PARAGRAPH = 110
SCRIPT_PAGES = 2                # pages whose script builds a table and sorts
TABLE_ROWS = 20_000             # rows of the table that the script builds
SORT_COUNT = 1_000_000          # numbers that the script sorts
SORT_PERIOD_MS = 10_000         # every 10 s
VIDEO_SECONDS = 20              # one loop of the video, 1280 by 720, 25 frames/s
VIDEO_RATE = 25
SOUND_SECONDS = 60              # one loop of the sound file
PDF_PAGES = 100
PDF_LINES_PER_PAGE = 48
ODT_PAGES = 100
ODT_IMAGES = 20
ODT_PARAGRAPHS_PER_PAGE = 5
ODT_IMAGE_PAGES = [5 * i + 2 for i in range(ODT_IMAGES)]    # pages 2, 7, 12, ... 97
SHEET_ROWS = 20_000             # data rows, below one row of headings
SHEET_COLUMNS = 20              # column T holds the formulas
CHART_ROWS = 200                # the chart shows the first rows of column T
FOLDER_FILES = 1_000
FOLDER_FILE_BYTES = 1_024
EDITOR_BYTES = 1_048_576        # 1 MB
FFMPEG_THREADS = "4"            # a fixed number, so that the result does not depend on the machine

ZIP_TIME = (2026, 12, 19, 0, 0, 0)
SYLLABLES = ["ka", "lo", "mi", "ne", "ru", "sa", "te", "vo", "xi", "zu", "bra", "cle", "dri", "flo",
             "gru", "pla", "sto", "tre", "an", "el", "or", "um", "is"]


def words(rng, count):
    out = []
    for _ in range(count):
        out.append("".join(rng.choice(SYLLABLES) for _ in range(rng.randint(1, 3))))
    return out


def paragraph(rng, count=WORDS_PER_PARAGRAPH):
    text = " ".join(words(rng, count))
    return text[0].upper() + text[1:] + "."


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mode = "wb" if isinstance(data, bytes) else "w"
    with open(path, mode) as f:
        f.write(data)


# -- images ---------------------------------------------------------------------------

def make_image(rng, path):
    """A picture of 1280 by 720: a gradient, shapes, and noise (a JPEG of a few
    hundred kilobytes, as a photograph would be)."""
    from PIL import Image, ImageDraw, ImageFilter
    w, h = IMAGE_SIZE
    c1 = tuple(rng.randint(0, 255) for _ in range(3))
    c2 = tuple(rng.randint(0, 255) for _ in range(3))
    base = Image.linear_gradient("L").resize((w, h)).rotate(rng.choice((0, 90, 180, 270)))
    image = Image.composite(Image.new("RGB", (w, h), c1), Image.new("RGB", (w, h), c2), base)
    draw = ImageDraw.Draw(image, "RGBA")
    for _ in range(60):
        x, y = rng.randint(0, w), rng.randint(0, h)
        r = rng.randint(20, 160)
        colour = tuple(rng.randint(0, 255) for _ in range(3)) + (rng.randint(60, 200),)
        if rng.random() < 0.5:
            draw.ellipse((x - r, y - r, x + r, y + r), fill=colour)
        else:
            draw.rectangle((x - r, y - r // 2, x + r, y + r // 2), fill=colour)
    image = image.filter(ImageFilter.GaussianBlur(2))
    noise = Image.effect_noise((w, h), 30).convert("RGB")
    image = Image.blend(image, noise, 0.12)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path, "JPEG", quality=IMAGE_QUALITY, optimize=False)


# -- the pages of the browser ---------------------------------------------------------

def text_page(rng, number, out):
    parts = [f"<!DOCTYPE html>\n<html><head><meta charset=\"utf-8\"><title>Text {number}</title>"
             "<style>body{font-family:sans-serif;max-width:60em;margin:1em auto}img{width:100%;height:auto}"
             "</style></head><body>\n", f"<h1>Text page {number}</h1>\n"]
    image_after = {2 * i + 1 for i in range(IMAGES_PER_PAGE)}      # after paragraph 1, 3, 5, ...
    index = 0
    for p in range(PARAGRAPHS_PER_PAGE):
        parts.append(f"<p>{paragraph(rng)}</p>\n")
        if p in image_after:
            index += 1
            name = f"img/t{number}-{index:02d}.jpg"
            make_image(rng, os.path.join(out, "Downloads", "workload", name))
            parts.append(f"<img src=\"{name}\" width=\"1280\" height=\"720\" alt=\"picture {index}\">\n")
    parts.append("</body></html>\n")
    write(os.path.join(out, "Downloads", "workload", f"text-{number}.html"), "".join(parts))


SCRIPT_PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Script %(n)d</title></head>
<body><h1>Script page %(n)d</h1>
<p id="state">starting</p>
<table id="t" border="1"></table>
<script>
// A table of %(rows)d rows, built once; every %(period)d ms an array of %(count)d
// numbers is made from a fixed generator and sorted.
var seed = %(seed)d;
function next() { seed = (seed * 1103515245 + 12345) %% 2147483648; return seed; }
var rows = [];
for (var i = 0; i < %(rows)d; i++) {
  rows.push("<tr><td>" + i + "</td><td>" + (next() %% 100000) + "</td><td>row " + i + "</td><td>" + (next() %% 1000) + "</td></tr>");
}
document.getElementById("t").innerHTML = rows.join("");
var rounds = 0;
function sortOnce() {
  var a = new Float64Array(%(count)d);
  for (var i = 0; i < a.length; i++) a[i] = next();
  a.sort();
  rounds++;
  document.getElementById("state").textContent = "rows: %(rows)d; sorts done: " + rounds + "; smallest: " + a[0];
}
sortOnce();
setInterval(sortOnce, %(period)d);
</script></body></html>
"""


def script_page(number, out):
    write(os.path.join(out, "Downloads", "workload", f"script-{number}.html"),
          SCRIPT_PAGE % dict(n=number, rows=TABLE_ROWS, count=SORT_COUNT, period=SORT_PERIOD_MS,
                             seed=SEED * 100 + number))


VIDEO_PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Video</title></head>
<body style="margin:0;background:#000">
<video id="v" src="video.webm" width="1280" height="720" loop controls style="display:block;margin:0 auto"></video>
<script>
// The host clicks the page once: a browser starts sound only after an input of the user.
document.addEventListener("click", function () { var v = document.getElementById("v"); if (v.paused) v.play(); });
</script></body></html>
"""


def ffmpeg(*args):
    subprocess.run(["nice", "-n", "19", "ionice", "-c", "3", "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error",
                    "-y", "-threads", FFMPEG_THREADS, *args], check=True)


def video(out):
    path = os.path.join(out, "Downloads", "workload", "video.webm")
    write(os.path.join(out, "Downloads", "workload", "video.html"), VIDEO_PAGE)
    ffmpeg("-f", "lavfi", "-i", f"testsrc2=size={IMAGE_SIZE[0]}x{IMAGE_SIZE[1]}:rate={VIDEO_RATE}:duration={VIDEO_SECONDS}",
           "-f", "lavfi", "-i", f"sine=frequency=440:beep_factor=4:duration={VIDEO_SECONDS}",
           "-c:v", "libvpx-vp9", "-b:v", "2M", "-deadline", "good", "-cpu-used", "4", "-row-mt", "1",
           "-c:a", "libopus", "-b:a", "64k", "-ac", "2", "-map_metadata", "-1", "-fflags", "+bitexact",
           "-flags:v", "+bitexact", "-flags:a", "+bitexact", path)


def sound(out):
    path = os.path.join(out, "workload", "sound.ogg")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ffmpeg("-f", "lavfi", "-i", f"sine=frequency=330:beep_factor=2:duration={SOUND_SECONDS}",
           "-c:a", "libopus", "-b:a", "64k", "-ac", "2", "-map_metadata", "-1", "-fflags", "+bitexact",
           "-flags:a", "+bitexact", path)


# -- the PDF file ---------------------------------------------------------------------

def pdf(rng, out):
    """100 pages of text (Helvetica), written by hand."""
    objects = []

    def add(body):
        objects.append(body)
        return len(objects)

    catalog = add(b"")
    pages_id = add(b"")
    font = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    kids = []
    for number in range(1, PDF_PAGES + 1):
        lines = [f"Page {number} of {PDF_PAGES}"]
        for _ in range(PDF_LINES_PER_PAGE):
            lines.append(" ".join(words(rng, 12)))
        stream = ["BT", "/F1 10 Tf", "13 TL", "50 800 Td"]
        for line in lines:
            stream.append(f"({line}) '")
        stream.append("ET")
        data = "\n".join(stream).encode("ascii")
        content = add(b"<< /Length %d >>\nstream\n" % len(data) + data + b"\nendstream")
        kids.append(add(f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 595 842] "
                        f"/Contents {content} 0 R /Resources << /Font << /F1 {font} 0 R >> >> >>".encode()))
    objects[catalog - 1] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode()
    objects[pages_id - 1] = (f"<< /Type /Pages /Count {PDF_PAGES} /Kids ["
                             + " ".join(f"{k} 0 R" for k in kids) + "] >>").encode()
    buffer = io.BytesIO()
    buffer.write(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(buffer.tell())
        buffer.write(f"{number} 0 obj\n".encode() + body + b"\nendobj\n")
    xref = buffer.tell()
    buffer.write(f"xref\n0 {len(objects) + 1}\n".encode() + b"0000000000 65535 f \n")
    for offset in offsets:
        buffer.write(f"{offset:010d} 00000 n \n".encode())
    buffer.write(f"trailer\n<< /Size {len(objects) + 1} /Root {catalog} 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode())
    write(os.path.join(out, "Downloads", "workload", "document.pdf"), buffer.getvalue())


# -- the documents of the office suite -------------------------------------------------

NS = ('xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
      'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
      'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
      'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
      'xmlns:draw="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0" '
      'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
      'xmlns:xlink="http://www.w3.org/1999/xlink" '
      'xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0" '
      'xmlns:chart="urn:oasis:names:tc:opendocument:xmlns:chart:1.0" '
      'xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2" '
      'xmlns:dc="http://purl.org/dc/elements/1.1/" office:version="1.2"')


def zip_add(archive, name, data, stored=False):
    info = zipfile.ZipInfo(name, ZIP_TIME)
    info.compress_type = zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    archive.writestr(info, data)


def manifest_xml(media, extra=()):
    entries = [f'<manifest:file-entry manifest:full-path="/" manifest:media-type="{media}"/>',
               '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>',
               '<manifest:file-entry manifest:full-path="styles.xml" manifest:media-type="text/xml"/>']
    entries += list(extra)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<manifest:manifest '
            'xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">\n'
            + "\n".join(entries) + "\n</manifest:manifest>\n")


def odt(rng, out):
    media = "application/vnd.oasis.opendocument.text"
    path = os.path.join(out, "workload", "office", "text-document.odt")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    body = []
    pictures = []
    image_pages = {page: n for n, page in enumerate(ODT_IMAGE_PAGES, 1)}
    for page in range(1, ODT_PAGES + 1):
        style = "Pfirst" if page == 1 else "Pbreak"
        body.append(f'<text:h text:style-name="{style}" text:outline-level="1">Page {page}</text:h>')
        count = 2 if page in image_pages else ODT_PARAGRAPHS_PER_PAGE
        for _ in range(count):
            body.append(f'<text:p text:style-name="Pbody">{paragraph(rng, 70)}</text:p>')
        if page in image_pages:
            n = image_pages[page]
            name = f"Pictures/image{n:02d}.jpg"
            tmp = os.path.join(WORK, "tmp-odt", f"image{n:02d}.jpg")
            make_image(rng, tmp)
            with open(tmp, "rb") as f:
                pictures.append((name, f.read()))
            body.append('<text:p text:style-name="Pbody"><draw:frame draw:style-name="fr1" draw:name="Image%d" '
                        'text:anchor-type="as-char" svg:width="16cm" svg:height="9cm">'
                        '<draw:image xlink:href="%s" xlink:type="simple" xlink:show="embed" xlink:actuate="onLoad"/>'
                        '</draw:frame></text:p>' % (n, name))
    content = ('<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content ' + NS + '>'
               '<office:automatic-styles>'
               '<style:style style:name="Pfirst" style:family="paragraph"><style:paragraph-properties fo:margin-bottom="0.3cm"/></style:style>'
               '<style:style style:name="Pbreak" style:family="paragraph"><style:paragraph-properties fo:break-before="page" fo:margin-bottom="0.3cm"/></style:style>'
               '<style:style style:name="Pbody" style:family="paragraph"><style:paragraph-properties fo:margin-bottom="0.25cm"/>'
               '<style:text-properties fo:font-size="11pt"/></style:style>'
               '<style:style style:name="fr1" style:family="graphic"><style:graphic-properties style:vertical-pos="top" '
               'style:horizontal-pos="center" style:wrap="none"/></style:style>'
               '</office:automatic-styles><office:body><office:text>' + "".join(body)
               + '</office:text></office:body></office:document-content>\n')
    styles = ('<?xml version="1.0" encoding="UTF-8"?>\n<office:document-styles ' + NS + '>'
              '<office:automatic-styles><style:page-layout style:name="pm1"><style:page-layout-properties '
              'fo:page-width="21cm" fo:page-height="29.7cm" fo:margin-top="2cm" fo:margin-bottom="2cm" '
              'fo:margin-left="2cm" fo:margin-right="2cm"/></style:page-layout></office:automatic-styles>'
              '<office:master-styles><style:master-page style:name="Standard" style:page-layout-name="pm1"/>'
              '</office:master-styles></office:document-styles>\n')
    extra = [f'<manifest:file-entry manifest:full-path="{n}" manifest:media-type="image/jpeg"/>' for n, _ in pictures]
    with zipfile.ZipFile(path, "w") as archive:
        zip_add(archive, "mimetype", media.encode(), stored=True)
        zip_add(archive, "META-INF/manifest.xml", manifest_xml(media, extra))
        zip_add(archive, "content.xml", content)
        zip_add(archive, "styles.xml", styles)
        for name, data in pictures:
            zip_add(archive, name, data, stored=True)
    shutil.rmtree(os.path.join(WORK, "tmp-odt"), ignore_errors=True)


def column_letter(index):
    return chr(ord("A") + index)


def ods(rng, out):
    media = "application/vnd.oasis.opendocument.spreadsheet"
    path = os.path.join(out, "workload", "office", "spreadsheet.ods")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    columns = SHEET_COLUMNS
    last = column_letter(columns - 1)
    rows = ['<table:table-row>' + "".join(
        f'<table:table-cell office:value-type="string"><text:p>col {column_letter(c)}</text:p></table:table-cell>'
        for c in range(columns - 1))
        + '<table:table-cell office:value-type="string"><text:p>sum</text:p></table:table-cell></table:table-row>']
    for r in range(2, SHEET_ROWS + 2):
        values = [rng.randint(0, 99999) / 100 for _ in range(columns - 1)]
        cells = "".join(f'<table:table-cell office:value-type="float" office:value="{v}"/>' for v in values)
        total = round(sum(values), 2)
        cells += (f'<table:table-cell table:formula="of:=SUM([.A{r}:.{column_letter(columns - 2)}{r}])" '
                  f'office:value-type="float" office:value="{total}"/>')
        rows.append(f"<table:table-row>{cells}</table:table-row>")
    chart_range = f"Sheet1.{last}2:Sheet1.{last}{CHART_ROWS + 1}"
    frame = ('<table:shapes><draw:frame draw:z-index="0" draw:name="Chart1" svg:width="16cm" svg:height="9cm" '
             'svg:x="1cm" svg:y="1cm"><draw:object xlink:href="./Object 1" xlink:type="simple" xlink:show="embed" '
             'xlink:actuate="onLoad"/></draw:frame></table:shapes>')
    content = ('<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content ' + NS + '>'
               '<office:body><office:spreadsheet><table:table table:name="Sheet1">' + frame
               + f'<table:table-column table:number-columns-repeated="{columns}"/>' + "".join(rows)
               + '</table:table></office:spreadsheet></office:body></office:document-content>\n')
    styles = ('<?xml version="1.0" encoding="UTF-8"?>\n<office:document-styles ' + NS + '/>\n')
    chart = ('<?xml version="1.0" encoding="UTF-8"?>\n<office:document-content ' + NS + '>'
             '<office:body><office:chart><chart:chart svg:width="16cm" svg:height="9cm" chart:class="chart:line">'
             f'<chart:plot-area chart:data-source-has-labels="none" table:cell-range-address="{chart_range}">'
             '<chart:axis chart:dimension="x" chart:name="primary-x"/><chart:axis chart:dimension="y" chart:name="primary-y"/>'
             f'<chart:series chart:values-cell-range-address="{chart_range}" chart:class="chart:line"/>'
             '</chart:plot-area></chart:chart></office:chart></office:body></office:document-content>\n')
    extra = ['<manifest:file-entry manifest:full-path="Object 1/" manifest:media-type="application/vnd.oasis.opendocument.chart"/>',
             '<manifest:file-entry manifest:full-path="Object 1/content.xml" manifest:media-type="text/xml"/>']
    with zipfile.ZipFile(path, "w") as archive:
        zip_add(archive, "mimetype", media.encode(), stored=True)
        zip_add(archive, "META-INF/manifest.xml", manifest_xml(media, extra))
        zip_add(archive, "content.xml", content)
        zip_add(archive, "styles.xml", styles)
        zip_add(archive, "Object 1/content.xml", chart)


# -- the folder and the editor file -----------------------------------------------------

def folder(rng, out):
    for n in range(1, FOLDER_FILES + 1):
        text = ""
        while len(text) < FOLDER_FILE_BYTES:
            text += " ".join(words(rng, 10)) + "\n"
        write(os.path.join(out, "workload", "folder", f"file-{n:04d}.txt"), text[:FOLDER_FILE_BYTES])


def editor_file(rng, out):
    text = []
    size = 0
    while size < EDITOR_BYTES:
        line = " ".join(words(rng, 12)) + "\n"
        text.append(line)
        size += len(line)
    data = "".join(text).encode("ascii")[:EDITOR_BYTES]
    write(os.path.join(out, "workload", "edit", "large.txt"), data)


# -- all of it -----------------------------------------------------------------------

def tool_version(name):
    found = subprocess.run([name, "-version"], capture_output=True, text=True).stdout.split("\n")[0]
    return found


def make(out):
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    rng = random.Random(SEED)
    for number in range(1, TEXT_PAGES + 1):
        text_page(rng, number, out)
    for number in range(1, SCRIPT_PAGES + 1):
        script_page(number, out)
    video(out)
    sound(out)
    pdf(rng, out)
    odt(rng, out)
    ods(rng, out)
    folder(rng, out)
    editor_file(rng, out)
    files = sorted(os.path.relpath(os.path.join(d, n), out) for d, _, names in os.walk(out) for n in names)
    archive = os.path.join(os.path.dirname(out), os.path.basename(out) + ".tar")
    with tarfile.open(archive, "w", format=tarfile.USTAR_FORMAT) as tar:
        for name in files:
            info = tar.gettarinfo(os.path.join(out, name), arcname=name)
            info.uid = info.gid = 0
            info.uname = info.gname = "root"
            info.mtime = 0
            info.mode = 0o644
            with open(os.path.join(out, name), "rb") as f:
                tar.addfile(info, f)
    return files, archive


def listing(out, files, archive):
    lines = ["# VT-014: the files of the reference workload (10-content.py)",
             f"# seed {SEED}; {tool_version('ffmpeg')}", ""]
    total = 0
    groups = {}
    for name in files:
        size = os.path.getsize(os.path.join(out, name))
        total += size
        if name.startswith("Downloads/workload/img/") or name.startswith("workload/folder/"):
            key = name.rsplit("/", 1)[0] + "/"
            count, bytes_, digest = groups.get(key, (0, 0, hashlib.sha256()))
            digest.update(f"{name} {sha256(os.path.join(out, name))}\n".encode())
            groups[key] = (count + 1, bytes_ + size, digest)
            continue
        lines.append(f"{sha256(os.path.join(out, name))}  {size:>9}  {name}")
    for key, (count, bytes_, digest) in sorted(groups.items()):
        lines.append(f"{digest.hexdigest()}  {bytes_:>9}  {key}  ({count} files; the digest is of the lines "
                     "\"NAME SHA-256\", one for each file, in the order of the names)")
    lines.append("")
    lines.append(f"{sha256(archive)}  {os.path.getsize(archive):>9}  content.tar  (all files, {len(files)} members, "
                 f"{total} bytes of content)")
    return "\n".join(lines) + "\n"


def main():
    check = sys.argv[1:] == ["--check"]
    if sys.argv[1:] not in ([], ["--check"]):
        print(__doc__)
        return 2
    out = os.path.join(WORK, "second" if check else "content")
    os.makedirs(WORK, exist_ok=True)
    files, archive = make(out)
    text = listing(out, files, archive)
    if check:
        with open(MANIFEST, encoding="utf-8") as f:
            same = f.read() == text
        print("the second run gives the manifest:", "the same" if same else "DIFFERENT")
        return 0 if same else 1
    write(MANIFEST, text)
    print(f"{len(files)} files, archive {archive} ({os.path.getsize(archive)} bytes); manifest {MANIFEST}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
