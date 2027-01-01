from pathlib import Path

import pymupdf


FONT_PATH = Path(
    r"C:\Windows\Fonts\Nirmala.ttc"
)


HINDI_TEXT = """
काल्पनिक सड़क दुर्घटना रिपोर्ट

एफआईआर संख्या: १२३/२०२६

दुर्घटना स्थल: उदाहरण मार्ग

शामिल वाहन: कार और बस

पीड़ित की आयु: ३२

घायलों की संख्या: २
"""


def generate_hindi_sample(output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not FONT_PATH.exists():
        raise FileNotFoundError(
            "Nirmala Hindi font not found."
        )

    archive = pymupdf.Archive(
        str(FONT_PATH.parent)
    )

    css = """
    @font-face {
        font-family: Nirmala;
        src: url(Nirmala.ttc);
    }

    body {
        font-family: Nirmala;
        font-size: 20pt;
        line-height: 1.8;
        color: black;
    }
    """

    html = "<body>" + "".join(
        f"<p>{line}</p>"
        for line in HINDI_TEXT.splitlines()
        if line.strip()
    ) + "</body>"

    with pymupdf.open() as digital:

        page = digital.new_page(
            width=595,
            height=842
        )

        spare_height, scale = page.insert_htmlbox(
            pymupdf.Rect(40, 40, 555, 802),
            html,
            css=css,
            archive=archive,
            scale_low=1
        )

        if spare_height < 0:
            raise ValueError(
                "Hindi sample does not fit on page."
            )

        pixmap = page.get_pixmap(
            dpi=300,
            alpha=False
        )

        with pymupdf.open() as scanned:

            scanned_page = scanned.new_page(
                width=595,
                height=842
            )

            scanned_page.insert_image(
                scanned_page.rect,
                pixmap=pixmap
            )

            scanned.save(
                str(output_path),
                garbage=4,
                deflate=True
            )

    return output_path


if __name__ == "__main__":

    destination = (
        Path(__file__).resolve().parents[1]
        / "samples"
        / "synthetic"
        / "hindi_scanned_fir.pdf"
    )

    result = generate_hindi_sample(destination)

    print(f"Generated synthetic PDF: {result}")