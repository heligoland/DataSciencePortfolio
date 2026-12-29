"""
Build sentiment_analysis_report.pdf.

Run sentiment_analysis.ipynb first: it saves results.json and the charts in
plots/, and every result quoted in this report is read from there.
"""

import json
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table,
    TableStyle,
)

HERE = Path(__file__).parent
OUTPUT_PDF = HERE / "sentiment_analysis_report.pdf"
AUTHOR = "Annelli Deyzel"
DATE = "December 2026"

MIDNIGHT = HexColor("#2C3E50")
TEAL = HexColor("#2F7284")
GREY = HexColor("#666666")
PAGE_W, PAGE_H = A4

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14.5,
                      textColor=HexColor("#222222"), spaceAfter=2.5 * mm)
STYLES = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=22,
                            leading=27, textColor=MIDNIGHT),
    "meta": ParagraphStyle("meta", parent=BODY, textColor=GREY,
                           spaceAfter=5 * mm),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=14,
                         leading=18, textColor=TEAL, spaceBefore=5 * mm,
                         spaceAfter=2.5 * mm, keepWithNext=1),
    "body": BODY,
    "bullet": ParagraphStyle("bullet", parent=BODY, leftIndent=5 * mm,
                             bulletIndent=1 * mm, spaceAfter=1.5 * mm),
    "caption": ParagraphStyle("caption", parent=BODY, fontSize=8.5,
                              leading=11, textColor=GREY,
                              spaceAfter=4 * mm),
}


def draw_footer(canvas, doc):
    """Draw the author, date and page number."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY)
    canvas.drawString(20 * mm, 10 * mm, f"{AUTHOR} | {DATE}")
    canvas.drawRightString(PAGE_W - 20 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def heading(text):
    """Return a section heading."""
    return Paragraph(text, STYLES["h1"])


def body(text):
    """Return a body paragraph."""
    return Paragraph(text, STYLES["body"])


def bullets(items):
    """Return a list of bullet paragraphs."""
    return [Paragraph(item, STYLES["bullet"], bulletText="\u2022")
            for item in items]


def figure(filename, caption, width_mm):
    """Return a chart with its caption, scaled to the given width."""
    path = str(HERE / "plots" / filename)
    pixel_w, pixel_h = ImageReader(path).getSize()
    width = width_mm * mm
    image = Image(path, width=width, height=width * pixel_h / pixel_w)
    return KeepTogether([image, Spacer(1, 1.5 * mm),
                         Paragraph(caption, STYLES["caption"])])


def table(rows, widths_mm, caption):
    """Return a styled table with its caption."""
    grid = Table(rows, colWidths=[width * mm for width in widths_mm])
    grid.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("LINEBELOW", (0, 1), (-1, -1), 0.4, HexColor("#CCCCCC")),
    ]))
    return KeepTogether([grid, Spacer(1, 1.5 * mm),
                         Paragraph(caption, STYLES["caption"])])


def build_report(results):
    """Write the PDF report from the notebook's saved results."""
    test, cv = results["test"], results["cv"]
    textblob, model = test["TextBlob"], test["Trained model"]
    majority = test['Always "Positive"']
    tuned = test["TextBlob, tuned cut-offs"]
    groups, similarity = results["groups"], results["similarity"]
    classes, unique = results["classes"], results["rows_unique"]
    neutral_row = results["matrices"]["Trained model"][1]
    neutral_share = [count / sum(neutral_row) for count in neutral_row]
    raw = cv["Logistic regression (C=1)"]["macro F1"]
    stripped = cv["  ... all stop words removed"]["macro F1"]
    negations = cv["  ... stop words removed, negations kept"]["macro F1"]

    story = [
        Paragraph("Sentiment Analysis of Amazon Product Reviews",
                  STYLES["title"]),
        Spacer(1, 2 * mm),
        Paragraph(f"NLP Capstone Project | {AUTHOR} | {DATE}",
                  STYLES["meta"]),
        heading("Summary"),
        *bullets([
            f"A model trained on star ratings finds "
            f"<b>{model['Negative recall']:.0%} of negative reviews</b>. "
            f"The rule-based TextBlob method finds "
            f"{textblob['Negative recall']:.0%}.",
            f"TextBlob is less accurate ({textblob['accuracy']:.0%}) than "
            f"labelling every review Positive ({majority['accuracy']:.0%}).",
            f"Two AmazonBasics battery products make up "
            f"{results['battery_share_reviews']:.0%} of reviews but "
            f"<b>{results['battery_share_negative']:.0%} of negative "
            f"reviews</b>.",
            "The trained model is still weak on neutral reviews, and on "
            "products other than batteries.",
        ]),

        heading("1. Dataset"),
        body(
            f"The Datafiniti Amazon Consumer Reviews dataset (May 2019, from "
            f"Kaggle) has {results['rows_raw']:,} rows and no missing review "
            f"text. Many reviews are repeated because the same review is "
            f"listed under several product pages. After removing repeats, "
            f"<b>{unique:,} distinct reviews</b> remain. Without this step, "
            f"copies of a review could appear in both the training and test "
            f"data and make results look better than they are."
        ),
        body(
            f"Star ratings supply the labels: 1-2 stars is Negative "
            f"({classes['Negative'] / unique:.1%}), 3 is Neutral "
            f"({classes['Neutral'] / unique:.1%}) and 4-5 is Positive "
            f"({classes['Positive'] / unique:.1%}). With so many positive "
            f"reviews, accuracy is misleading. The main measure is therefore "
            f"macro F1, which counts all three classes equally."
        ),
        figure("01_star_ratings.png",
               "Figure 1. Star ratings after removing repeated reviews.", 85),

        heading("2. Preprocessing"),
        body(
            "Reviews were stripped of surrounding spaces, lower-cased, and "
            "processed with spaCy (en_core_web_md). Two filtered versions "
            "were created by removing punctuation and stop words and reducing "
            "words to their base form. spaCy's stop-word list includes "
            "\"not\", \"no\" and \"never\", so \"this is not good and i would "
            "never buy it again\" becomes \"good buy\". The second version "
            "keeps these negations."
        ),
        table([
            ["Text given to the same model", "Macro F1"],
            ["Lower-cased only", f"{raw:.3f}"],
            ["Stop words removed, negations kept", f"{negations:.3f}"],
            ["All stop words removed", f"{stripped:.3f}"],
        ], [75, 25], "Table 1. Effect of stop-word removal (5-fold "
                     "cross-validation on the training set)."),
        body("Removing stop words made results worse, so the final model uses "
             "the lower-cased text."),

        heading("3. Method"),
        *bullets([
            "<b>Baselines:</b> always answering Positive; TextBlob polarity "
            "with cut-offs of -0.1 and 0.1; and TextBlob with cut-offs tuned "
            "on the training set.",
            "<b>Trained models:</b> logistic regression, a linear support "
            "vector machine and Naive Bayes, all using TF-IDF scores for "
            "words and word pairs. Logistic regression (C=3) had the best "
            "cross-validated macro F1, although several options were close.",
            f"<b>Testing:</b> choices were made using {results['n_train']:,} "
            f"training reviews. The other {results['n_test']:,} were used "
            f"only for the final comparison.",
        ]),

        heading("4. Results"),
        table([
            ["Method", "Accuracy", "Macro F1", "95% interval",
             "Negatives found"],
            *[[name, f"{row['accuracy']:.1%}", f"{row['macro F1']:.2f}",
               f"{row['F1 low']:.2f} to {row['F1 high']:.2f}",
               f"{row['Negative recall']:.0%}"]
              for name, row in test.items()],
        ], [48, 25, 25, 32, 34], "Table 2. Results on the test set."),
        body(
            f"The trained model raises macro F1 from "
            f"{textblob['macro F1']:.2f} to {model['macro F1']:.2f}. When it "
            f"flags a review as negative it is right "
            f"{model['Negative precision']:.0%} of the time, against "
            f"{textblob['Negative precision']:.0%} for TextBlob. Tuning "
            f"TextBlob's cut-offs did not improve its macro F1 "
            f"({tuned['macro F1']:.2f}). On accuracy alone, the trained model "
            f"is only slightly ahead of always answering Positive; its value "
            f"lies in finding unhappy customers."
        ),
        figure("03_confusion_matrices.png",
               "Figure 2. Share of each actual class given each label, with "
               "review counts in brackets.", 120),
        body(
            f"Neutral reviews are the weak point. Only "
            f"{neutral_share[1]:.0%} are recognised and "
            f"{neutral_share[2]:.0%} are labelled Positive. Many 3-star "
            f"reviews are mixed or mildly positive, so the label itself is "
            f"uncertain."
        ),
        figure("04_top_terms.png",
               "Figure 3. Terms with the strongest influence on the trained "
               "model.", 115),

        heading("5. Which products attract complaints?"),
        body(
            f"By star rating, {results['battery_rate']:.1%} of battery "
            f"reviews are negative, against {results['other_rate']:.1%} for "
            f"everything else. Strong negative terms such as \"dead\", "
            f"\"very short\" and \"week\" suggest that battery life is the "
            f"main complaint."
        ),
        figure("05_complaints_by_product.png",
               "Figure 4. Share of negative reviews, for the highest-ranking "
               "products with at least 150 distinct reviews.", 150),

        heading("6. Review similarity"),
        body(
            f"spaCy's similarity score compares averaged word vectors. It "
            f"captures topic rather than opinion: two opposite reviews of "
            f"batteries score {similarity['Opposite opinions']:.2f}, higher "
            f"than two reviews making the same complaint "
            f"({similarity['Same complaint']:.2f}). Randomly paired reviews "
            f"have a median of {similarity['random']:.2f}. The score is not a "
            f"reliable sign that two reviews agree."
        ),

        heading("7. Strengths and limitations"),
        *bullets([
            "<b>Strength:</b> the model is quick to train, needs no special "
            "hardware, and shows which words drive its decisions.",
            f"<b>Uneven across products:</b> it finds "
            f"{groups['Batteries']['Negative recall']:.0%} of negative "
            f"battery reviews but only "
            f"{groups['Other products']['Negative recall']:.0%} for other "
            f"products. The second figure rests on "
            f"{groups['Other products']['actual negatives']:.0f} reviews, so "
            f"it is approximate.",
            "<b>Imperfect labels:</b> some ratings contradict the text, such "
            "as a 1-star review reading \"just what i needed. thank you\".",
            "<b>Limited context:</b> counting words and word pairs misses "
            "sarcasm, mixed opinions and complaints about a competitor.",
        ]),
        body("The next step would be to fine-tune a transformer such as "
             "DistilBERT, which reads words in context, and to test on "
             "product categories the model has not seen."),
    ]

    document = SimpleDocTemplate(
        str(OUTPUT_PDF), pagesize=A4, topMargin=18 * mm,
        bottomMargin=20 * mm, leftMargin=20 * mm, rightMargin=20 * mm,
        title="Sentiment Analysis of Amazon Product Reviews", author=AUTHOR,
    )
    document.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)


if __name__ == "__main__":
    build_report(json.loads(
        (HERE / "results.json").read_text(encoding="utf-8")
    ))
    print(f"Saved {OUTPUT_PDF.name}")
