"""
Build telco_customer_churn_report.pdf.

Repeats the preprocessing and models from telco_customer_churn.ipynb, so the
main results match the notebook. It also adds three things the notebook does
not cover: churn rates by customer group, repeated cross-validation, and the
effect of changing the cut-off for flagging a customer.

Needs pandas, scikit-learn, matplotlib and reportlab. Takes about a minute.
"""

from pathlib import Path

import matplotlib
import pandas as pd
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (
    Image, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table,
    TableStyle,
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, confusion_matrix, precision_score, recall_score,
    roc_auc_score,
)
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split
from sklearn.preprocessing import MinMaxScaler

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be set first)

HERE = Path(__file__).parent
OUTPUT_PDF = HERE / "telco_customer_churn_report.pdf"
PLOT_DIR = HERE / "plots"
AUTHOR = "Annelli Deyzel"
DATE = "December 2026"
SEED = 42

BLUE, ORANGE, INK = "#257de0", "#f47230", "#191919"
plt.rcParams.update({
    "savefig.dpi": 200, "savefig.bbox": "tight", "font.size": 9,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlelocation": "left", "axes.titleweight": "bold",
    "axes.titlesize": 11, "text.color": INK,
})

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


def load_customers():
    """Load and clean the data as in the notebook."""
    customers = pd.read_csv(HERE / "Telco-Customer-Churn.csv")
    rows_loaded = len(customers)
    customers["TotalCharges"] = pd.to_numeric(
        customers["TotalCharges"], errors="coerce"
    )
    customers = customers.dropna().drop(columns="customerID")
    customers["Churn"] = customers["Churn"].map({"Yes": 1, "No": 0})
    return customers.reset_index(drop=True), rows_loaded


def prepare_features(customers):
    """Return scaled features and the target, as in the notebook."""
    dummies = pd.get_dummies(customers, drop_first=True)
    redundant = [column for column in dummies.columns
                 if "No internet service" in column
                 or "No phone service" in column]
    dummies = dummies.drop(columns=redundant)
    target = dummies.pop("Churn")
    scaled = MinMaxScaler().fit_transform(dummies)
    return pd.DataFrame(scaled, columns=dummies.columns), target


def make_models():
    """Return new, untrained copies of the notebook's two models."""
    return {
        "Logistic regression": LogisticRegression(
            max_iter=1000, random_state=SEED),
        "Random forest": RandomForestClassifier(
            n_estimators=2000, max_features="sqrt", max_leaf_nodes=50,
            oob_score=True, random_state=SEED, n_jobs=-1),
    }


def score(actual, predicted):
    """Return the main measures for one set of predictions."""
    return {
        "accuracy": accuracy_score(actual, predicted),
        "precision": precision_score(actual, predicted),
        "recall": recall_score(actual, predicted),
        "matrix": confusion_matrix(actual, predicted),
    }


def cross_validate_models(features, target):
    """Compare recall over ten train/test splits (5 folds, repeated twice)."""
    folds = RepeatedStratifiedKFold(n_splits=5, n_repeats=2,
                                    random_state=SEED)
    rows = []
    for train, test in folds.split(features, target):
        rows.append({
            name: recall_score(
                target.iloc[test],
                model.fit(features.iloc[train], target.iloc[train])
                .predict(features.iloc[test]))
            for name, model in make_models().items()
        })
    return pd.DataFrame(rows)


def plot_churn_rates(customers):
    """Save churn rates by contract type and by time as a customer."""
    tenure_group = pd.cut(
        customers["tenure"], [0, 12, 24, 48, 72],
        labels=["Up to 1 year", "1 to 2 years", "2 to 4 years",
                "4 to 6 years"])
    panels = {
        "By contract": customers.groupby("Contract")["Churn"].mean(),
        "By time as a customer": customers.groupby(
            tenure_group, observed=True)["Churn"].mean(),
    }
    fig, axes = plt.subplots(1, 2, figsize=(8, 2.3))
    for ax, (title, rates) in zip(axes, panels.items()):
        rates = rates[::-1]
        bars = ax.barh(rates.index.astype(str), rates, color=BLUE, height=0.6)
        ax.bar_label(bars, labels=[f"{rate:.0%}" for rate in rates],
                     padding=3)
        ax.set(title=title, xticks=[], xlim=(0, 0.55))
        ax.spines["bottom"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.tight_layout(w_pad=3)
    fig.savefig(PLOT_DIR / "01_churn_rates.png")
    plt.close(fig)


def plot_matrices(results):
    """Save the two models' confusion matrices side by side."""
    labels = ["Stayed", "Left"]
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.9), sharey=True)
    for ax, (name, result) in zip(axes, results.items()):
        counts = result["matrix"]
        shares = counts / counts.sum(axis=1, keepdims=True)
        ax.imshow(shares, cmap="Blues", vmin=0, vmax=1)
        for row in range(2):
            for col in range(2):
                ax.text(col, row,
                        f"{shares[row, col]:.0%}\n({counts[row, col]:,})",
                        ha="center", va="center",
                        color="white" if shares[row, col] > 0.6 else INK)
        ax.set(title=name, xticks=[0, 1], yticks=[0, 1], xticklabels=labels,
               yticklabels=labels, xlabel="Predicted")
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_ylabel("Actual")
    fig.savefig(PLOT_DIR / "02_confusion_matrices.png")
    plt.close(fig)


def plot_cut_offs(actual, probability):
    """Save precision and recall for a range of cut-offs."""
    cut_offs = [step / 100 for step in range(10, 71, 2)]
    recall = [recall_score(actual, probability >= cut) for cut in cut_offs]
    precision = [precision_score(actual, probability >= cut)
                 for cut in cut_offs]
    fig, ax = plt.subplots(figsize=(6.5, 2.7))
    for values, colour, label in [
        (recall, BLUE, "Churners found (recall)"),
        (precision, ORANGE, "Flags that are right (precision)"),
    ]:
        ax.plot(cut_offs, values, color=colour, linewidth=2)
        ax.text(0.71, values[-1], label, va="center")
    ax.axvline(0.5, color="#9c9c9c", linewidth=1, linestyle="--")
    ax.text(0.505, 0.97, "Default", color="#666666", va="center")
    ax.set(xlabel="Flag customers whose churn probability is at least...",
           xlim=(0.1, 0.7), ylim=(0, 1))
    ax.xaxis.set_major_formatter(lambda value, _: f"{value:.0%}")
    ax.yaxis.set_major_formatter(lambda value, _: f"{value:.0%}")
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    fig.savefig(PLOT_DIR / "03_cut_offs.png")
    plt.close(fig)


def build_report():
    """Run the analysis and write the PDF."""
    PLOT_DIR.mkdir(exist_ok=True)
    customers, rows_loaded = load_customers()
    features, target = prepare_features(customers)
    x_train, x_test, y_train, y_test = train_test_split(
        features, target, test_size=0.25, random_state=SEED)

    models, results, probabilities = make_models(), {}, {}
    for name, model in models.items():
        model.fit(x_train, y_train)
        results[name] = score(y_test, model.predict(x_test))
        probabilities[name] = model.predict_proba(x_test)[:, 1]
        results[name]["auc"] = roc_auc_score(y_test, probabilities[name])
    cv_recall = cross_validate_models(features, target)

    plot_churn_rates(customers)
    plot_matrices(results)
    logistic_probability = probabilities["Logistic regression"]
    plot_cut_offs(y_test, logistic_probability)

    logistic, forest = results.values()
    lower = score(y_test, logistic_probability >= 0.3)
    found, missed = logistic["matrix"][1, 1], logistic["matrix"][1, 0]
    churners = found + missed
    always_stay = 1 - y_test.mean()
    churn_rate = customers["Churn"].mean()
    new_monthly = ((customers["Contract"] == "Month-to-month")
                   & (customers["tenure"] <= 12))
    new_share = new_monthly.mean()
    new_rate = customers.loc[new_monthly, "Churn"].mean()
    new_churn_share = (customers.loc[new_monthly, "Churn"].sum()
                       / customers["Churn"].sum())
    by_internet = customers.groupby("InternetService")["Churn"].mean()
    by_payment = customers.groupby("PaymentMethod")["Churn"].mean()
    wins = (cv_recall["Logistic regression"]
            > cv_recall["Random forest"]).sum()
    cv_mean = cv_recall.mean()
    oob = models["Random forest"].oob_score_

    story = [
        Paragraph("Predicting Customer Churn for a Telecom Company",
                  STYLES["title"]),
        Spacer(1, 2 * mm),
        Paragraph(f"Machine Learning Capstone Project | {AUTHOR} | {DATE}",
                  STYLES["meta"]),
        heading("Summary"),
        *bullets([
            f"Customers in their first year on a month-to-month contract are "
            f"{new_share:.0%} of all customers but <b>{new_churn_share:.0%} "
            f"of those who leave</b>.",
            f"Logistic regression is the better choice of the two models "
            f"tested. It finds {logistic['recall']:.0%} of churners, against "
            f"{forest['recall']:.0%} for the random forest, with almost the "
            f"same accuracy ({logistic['accuracy']:.0%} and "
            f"{forest['accuracy']:.0%}).",
            f"Flagging customers at a 30% churn probability instead of 50% "
            f"would find <b>{lower['recall']:.0%} of churners</b>, but about "
            f"half of the customers flagged would have stayed anyway.",
        ]),

        heading("1. Aim and data"),
        body(
            "Keeping a customer usually costs less than winning a new one. "
            "This project predicts which customers of a telecom company are "
            "likely to leave, so that they can be offered a reason to stay."
        ),
        body(
            f"The Telco Customer Churn dataset, a widely used teaching "
            f"dataset, has {rows_loaded:,} customers. Each row describes a "
            f"customer's services, contract, payment method and charges, and "
            f"whether they left. After cleaning, {churn_rate:.1%} of the "
            f"remaining {len(customers):,} had left."
        ),

        heading("2. Who leaves?"),
        figure("01_churn_rates.png",
               "Figure 1. Share of customers who left, by contract type and "
               "time as a customer.", 150),
        body(
            f"Contract type and time as a customer show the clearest "
            f"differences. Among customers in their first year on a "
            f"month-to-month contract, {new_rate:.0%} left. Churn is also "
            f"high among customers with fibre-optic internet "
            f"({by_internet['Fiber optic']:.0%}, against "
            f"{by_internet['DSL']:.0%} for DSL) and those who pay by "
            f"electronic check ({by_payment['Electronic check']:.0%})."
        ),
        body(
            "These are associations, not proof of cause. Moving customers to "
            "longer contracts would not necessarily make them stay: people "
            "who already plan to stay may be the ones who choose them."
        ),

        heading("3. Method"),
        *bullets([
            f"<b>Cleaning:</b> {rows_loaded - len(customers)} new customers "
            f"with no total charges yet were removed, leaving "
            f"{len(customers):,}. Customer IDs were dropped.",
            f"<b>Preparation:</b> categories were converted to yes/no "
            f"columns, duplicated information was removed, and all values "
            f"were scaled from 0 to 1. This gave {features.shape[1]} "
            f"features.",
            "<b>Models:</b> logistic regression, and a random forest of "
            "2,000 decision trees with at most 50 leaves each.",
            f"<b>Testing:</b> the models learned from {len(x_train):,} "
            f"customers and were tested on the other {len(x_test):,}.",
        ]),

        heading("4. Results"),
        table([
            ["Model", "Accuracy", "Precision", "Recall", "ROC AUC"],
            ['Always "stays"', f"{always_stay:.1%}", "-", "0.0%", "0.500"],
            *[[name, f"{row['accuracy']:.1%}", f"{row['precision']:.1%}",
               f"{row['recall']:.1%}", f"{row['auc']:.3f}"]
              for name, row in results.items()],
        ], [50, 28, 28, 28, 28],
            "Table 1. Test results. Precision is the share of flagged "
            "customers who left. Recall is the share of leavers who were "
            "flagged. ROC AUC measures how well customers are ranked by risk "
            "(0.5 is chance, 1 is perfect)."),
        body(
            f"Predicting that nobody leaves would already be "
            f"{always_stay:.0%} accurate, so accuracy says little here. "
            f"Recall matters more, assuming that losing a customer costs more "
            f"than an unnecessary offer. Logistic regression found {found} of "
            f"the {churners} churners in the test set, and the random forest "
            f"found {forest['matrix'][1, 1]}."
        ),
        figure("02_confusion_matrices.png",
               "Figure 2. Share of each actual group given each prediction, "
               "with customer counts in brackets.", 115),
        body(
            f"The recall advantage is consistent: logistic regression had "
            f"the higher recall in {wins} of {len(cv_recall)} repeated "
            f"train/test splits, averaging "
            f"{cv_mean['Logistic regression']:.0%} against "
            f"{cv_mean['Random forest']:.0%}. It is also faster and easier to "
            f"explain. The random forest raises fewer false alarms "
            f"({forest['matrix'][0, 1]} against "
            f"{logistic['matrix'][0, 1]}), so it would suit a company whose "
            f"retention offers are expensive. Its out-of-bag accuracy, an "
            f"internal check on unseen data, was {oob:.1%}, in line with the "
            f"test result."
        ),

        heading("5. Choosing when to act"),
        body(
            f"At the default setting, even the better model misses "
            f"{missed / churners:.0%} of churners. The two models rank "
            f"customers by risk almost equally well (ROC AUC "
            f"{logistic['auc']:.3f} and {forest['auc']:.3f}), so the cut-off "
            f"for flagging a customer matters more than the choice of model."
        ),
        figure("03_cut_offs.png",
               "Figure 3. Effect of the cut-off on logistic regression, "
               "measured on the test set.", 130),
        body(
            f"Lowering the cut-off from 50% to 30% raises the churners found "
            f"from {found} to {lower['matrix'][1, 1]} of {churners}. The cost "
            f"is more false alarms: {lower['matrix'][0, 1]} instead of "
            f"{logistic['matrix'][0, 1]}. The right setting depends on the "
            f"cost of an offer and the value of a retained customer, which "
            f"this dataset does not include."
        ),

        heading("6. Recommendations"),
        *bullets([
            "Focus retention work on customers in their first year on "
            "month-to-month contracts.",
            "Use logistic regression to rank customers by risk, and set the "
            "cut-off from real costs rather than leaving it at 50%.",
            "Look into why fibre-optic customers leave more often, for "
            "example price or service quality.",
            "Test offers on a random group of customers first, to see whether "
            "they actually reduce churn.",
        ]),

        heading("7. Limitations"),
        *bullets([
            "The data is a single snapshot, with no information on when or "
            "why customers left.",
            "Any cut-off should be chosen on separate data. The 30% example "
            "shows the trade-off and has not been optimised.",
            "Results from this dataset may not carry over to another "
            "company.",
        ]),
    ]

    document = SimpleDocTemplate(
        str(OUTPUT_PDF), pagesize=A4, topMargin=18 * mm,
        bottomMargin=20 * mm, leftMargin=20 * mm, rightMargin=20 * mm,
        title="Predicting Customer Churn for a Telecom Company",
        author=AUTHOR,
    )
    document.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)
    print(f"Saved {OUTPUT_PDF.name}")


if __name__ == "__main__":
    build_report()
