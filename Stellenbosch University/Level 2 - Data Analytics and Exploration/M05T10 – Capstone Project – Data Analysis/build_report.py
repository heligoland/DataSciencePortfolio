"""
Generate a professional EDA Report PDF for the Automobile dataset.
Uses ReportLab Platypus for multi-page layout with embedded plots.

Visual formatting uses a refined teal-blue / midnight colour scheme.
"""

import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak,
    Table, TableStyle, KeepTogether,
)
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib import colors

# ── Paths ────────────────────────────────────────────────────────────
PLOT_DIR = "plots"
OUTPUT_PDF = "EDA Report - Automobile Dataset.pdf"

# ── Colours ──────────────────────────────────────────────────────────
MIDNIGHT = HexColor("#2C3E50")       # deep navy-blue
TEAL = HexColor("#4A90A4")           # soft teal (primary accent)
DUSTY_ROSE = HexColor("#C9897B")     # warm dusty rose (complement)
LIGHT_GREY = HexColor("#F5F5F5")
MID_GREY = HexColor("#666666")

COVER_BG = TEAL
COVER_ACCENT = MIDNIGHT
HEADER_BAR = TEAL
FOOTER_BAR = MIDNIGHT
HR_COLOR = MIDNIGHT
H1_COLOR = TEAL
H2_COLOR = MIDNIGHT
TABLE_HEADER_BG = TEAL
TABLE_ALT_ROW = HexColor("#EDF5F7")  # soft teal tint

PAGE_W, PAGE_H = A4


# ── Custom Styles ────────────────────────────────────────────────────
def build_styles():
    """Return a dictionary of custom paragraph styles."""
    ss = getSampleStyleSheet()

    styles = {}

    styles["cover_title"] = ParagraphStyle(
        "cover_title", parent=ss["Title"],
        fontSize=32, leading=38, textColor=white,
        alignment=TA_CENTER, spaceAfter=6 * mm,
        fontName="Helvetica-Bold",
    )
    styles["cover_subtitle"] = ParagraphStyle(
        "cover_subtitle", parent=ss["Normal"],
        fontSize=14, leading=18, textColor=HexColor("#2C3E50"),
        alignment=TA_CENTER, spaceAfter=4 * mm,
        fontName="Helvetica",
    )
    styles["cover_meta"] = ParagraphStyle(
        "cover_meta", parent=ss["Normal"],
        fontSize=11, leading=15, textColor=HexColor("#D6ECF0"),
        alignment=TA_CENTER, fontName="Helvetica",
    )
    styles["h1"] = ParagraphStyle(
        "h1", parent=ss["Heading1"],
        fontSize=20, leading=26, textColor=H1_COLOR,
        spaceBefore=14 * mm, spaceAfter=5 * mm,
        fontName="Helvetica-Bold",
    )
    styles["h2"] = ParagraphStyle(
        "h2", parent=ss["Heading2"],
        fontSize=14, leading=19, textColor=H2_COLOR,
        spaceBefore=8 * mm, spaceAfter=3 * mm,
        fontName="Helvetica-Bold",
    )
    styles["body"] = ParagraphStyle(
        "body", parent=ss["Normal"],
        fontSize=10.5, leading=15, textColor=HexColor("#333333"),
        alignment=TA_JUSTIFY, spaceAfter=3 * mm,
        fontName="Helvetica",
    )
    styles["body_bold"] = ParagraphStyle(
        "body_bold", parent=styles["body"],
        fontName="Helvetica-Bold",
    )
    styles["caption"] = ParagraphStyle(
        "caption", parent=ss["Normal"],
        fontSize=9, leading=12, textColor=MID_GREY,
        alignment=TA_CENTER, spaceAfter=6 * mm,
        fontName="Helvetica-Oblique",
    )
    styles["bullet"] = ParagraphStyle(
        "bullet", parent=styles["body"],
        leftIndent=12 * mm, bulletIndent=5 * mm,
        spaceBefore=1.5 * mm, spaceAfter=1.5 * mm,
    )
    styles["toc_item"] = ParagraphStyle(
        "toc_item", parent=styles["body"],
        fontSize=11, leading=18, leftIndent=8 * mm,
    )

    return styles


# ── Page Templates ───────────────────────────────────────────────────
def cover_page(canvas, doc):
    """Draw the cover page background and decorations."""
    canvas.saveState()
    # Full-page orange background
    canvas.setFillColor(COVER_BG)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # Accent bar at bottom
    canvas.setFillColor(COVER_ACCENT)
    canvas.rect(0, 0, PAGE_W, 8 * mm, fill=1, stroke=0)

    # Thin accent line
    canvas.setStrokeColor(COVER_ACCENT)
    canvas.setLineWidth(1.5)
    y_line = PAGE_H * 0.42
    canvas.line(60 * mm, y_line, PAGE_W - 60 * mm, y_line)

    canvas.restoreState()


def normal_page(canvas, doc):
    """Draw header and footer on standard pages."""
    canvas.saveState()

    # Header bar (orange)
    canvas.setFillColor(HEADER_BAR)
    canvas.rect(0, PAGE_H - 12 * mm, PAGE_W, 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(20 * mm, PAGE_H - 8.5 * mm,
                      "EDA Report \u2014 Automobile Dataset")
    canvas.drawRightString(PAGE_W - 20 * mm, PAGE_H - 8.5 * mm,
                           "Annelli Deyzel | April 2026")

    # Footer (dark slate)
    canvas.setFillColor(FOOTER_BAR)
    canvas.rect(0, 0, PAGE_W, 6 * mm, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(PAGE_W / 2, 1.8 * mm,
                             f"Page {doc.page}")

    canvas.restoreState()


# ── Helper flowables ─────────────────────────────────────────────────
def section_hr():
    return HRFlowable(
        width="100%", thickness=0.8, color=HR_COLOR,
        spaceBefore=2 * mm, spaceAfter=4 * mm,
    )


def add_image(story, filename, caption_text, styles, width=155 * mm,
              height=None):
    """Add an image with a caption to the story."""
    path = os.path.join(PLOT_DIR, filename)
    if not os.path.exists(path):
        story.append(Paragraph(
            f"[Image not found: {filename}]", styles["body"])
        )
        return
    img = Image(path, width=width, height=height or width * 0.62)
    img.hAlign = "CENTER"
    story.append(KeepTogether(
        [img, Spacer(1, 2 * mm),
            Paragraph(caption_text, styles["caption"])])
    )


def stat_table(data, col_widths, styles):
    """Build a nicely styled data table."""
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 9),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, TABLE_ALT_ROW]),
        ("GRID", (0, 0), (-1, -1), 0.4, HexColor("#CCCCCC")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    tbl.hAlign = "CENTER"
    return tbl


# ── Build the Report ─────────────────────────────────────────────────
def build_report():
    styles = build_styles()

    doc = SimpleDocTemplate(
        OUTPUT_PDF, pagesize=A4,
        topMargin=20 * mm, bottomMargin=14 * mm,
        leftMargin=20 * mm, rightMargin=20 * mm,
    )

    story = []

    # ── COVER PAGE ───────────────────────────────────────────────────
    story.append(Spacer(1, 65 * mm))
    story.append(Paragraph(
        "Exploratory Data Analysis", styles["cover_title"])
    )
    story.append(Paragraph(
        "Automobile Dataset", styles["cover_subtitle"])
    )
    story.append(Spacer(1, 18 * mm))
    story.append(Paragraph(
        "Annelli Deyzel \u2013 AD25100019087", styles["cover_meta"])
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "10 April 2026", styles["cover_meta"])
    )
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "HyperionDev Data Science Bootcamp", styles["cover_meta"])
    )
    story.append(PageBreak())

    # ── TABLE OF CONTENTS ────────────────────────────────────────────
    story.append(Paragraph("Table of Contents", styles["h1"]))
    story.append(section_hr())
    toc_items = [
        "1. Introduction",
        "2. Dataset Description",
        "3. Data Cleaning",
        "4. Missing Data Management",
        "5. Data Stories and Visualisations",
        "6. Findings and Conclusion",
    ]
    for item in toc_items:
        story.append(Paragraph(item, styles["toc_item"]))
    story.append(PageBreak())

    # ── 1. INTRODUCTION ──────────────────────────────────────────────
    story.append(Paragraph("1. Introduction", styles["h1"]))
    story.append(section_hr())
    story.append(Paragraph(
        "This report presents an exploratory data analysis (EDA) of the "
        "<b>Automobile</b> dataset, which contains specifications and pricing "
        "information for 205 automobile models from 22 different "
        "manufacturers. The dataset includes 26 features covering physical "
        "dimensions, engine characteristics, fuel economy, and pricing.",
        styles["body"],
    ))
    story.append(Paragraph(
        "The objective of this analysis is to clean and prepare the data, "
        "then explore relationships between key variables to uncover patterns "
        "and insights. Specifically, we investigate which cars offer the best "
        "value in terms of fuel economy relative to price, which "
        "manufacturers prioritise efficiency, and how engine size relates to "
        "cost and performance.",
        styles["body"],
    ))
    story.append(Paragraph(
        "Key features in the dataset include: manufacturer (make), body "
        "style, drive configuration, engine size, horsepower, fuel efficiency "
        "(city and highway MPG), and price. The data spans a range of vehicle "
        "types from compact hatchbacks to luxury sedans and convertibles.",
        styles["body"],
    ))

    # ── 2. DATASET DESCRIPTION ───────────────────────────────────────
    story.append(Paragraph("2. Dataset Description", styles["h1"]))
    story.append(section_hr())
    story.append(Paragraph(
        "The analysis uses the <b>automobile.txt</b> file (205 rows, 26 "
        "columns) as the primary data source. Key variables include:",
        styles["body"],
    ))
    var_data = [
        ["Variable", "Type", "Description"],
        ["make", "Categorical",
            "Manufacturer name (e.g. toyota, bmw, honda)"],
        ["fuel-type", "Categorical",
            "Fuel type (gas or diesel)"],
        ["body-style", "Categorical",
            "Vehicle body style (sedan, hatchback, wagon, etc.)"],
        ["drive-wheels", "Categorical",
            "Drive configuration (fwd, rwd, 4wd)"],
        ["engine-size", "Numeric", "Engine displacement in cubic inches"],
        ["horsepower", "Numeric", "Peak engine horsepower"],
        ["city-mpg", "Numeric", "City fuel economy (miles per gallon)"],
        ["highway-mpg", "Numeric",
            "Highway fuel economy (miles per gallon)"],
        ["price", "Numeric", "Manufacturer suggested retail price ($)"],
    ]
    story.append(Spacer(1, 3 * mm))
    story.append(stat_table(var_data, [32 * mm, 25 * mm, 106 * mm], styles))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "The dataset contains 205 observations spanning 22 manufacturers. "
        "After cleaning, 193 observations are retained across 24 columns.",
        styles["body"],
    ))

    # ── 3. DATA CLEANING ─────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("3. Data Cleaning", styles["h1"]))
    story.append(section_hr())
    story.append(Paragraph(
        "The following cleaning steps were applied to prepare the data for "
        "analysis:",
        styles["body"],
    ))
    cleaning_steps = [
        "<b>Column removal:</b> Two columns were removed as they were not "
        "required for this analysis. The <font face='Courier'>symboling"
        "</font> column (an insurance risk rating) and the "
        "<font face='Courier'>normalized-losses</font> column (average "
        "insurance loss payment) were dropped, reducing the feature set to "
        "24 columns.",
        "<b>Duplicate check:</b> The dataset was checked for duplicate rows. "
        "No duplicate entries were found, so no rows were removed at this "
        "stage.",
        "<b>Missing value removal:</b> Missing values in this dataset are "
        "encoded as '?' rather than standard NaN values. All '?' entries "
        "were replaced with NaN, and rows containing any missing values "
        "were discarded.",
        "<b>Data type conversion:</b> After cleaning, several columns that "
        "contained numerical data stored as strings were converted to their "
        "appropriate types. The columns <font face='Courier'>bore</font> "
        "and <font face='Courier'>stroke</font> were converted to float, "
        "while <font face='Courier'>horsepower</font>, "
        "<font face='Courier'>peak-rpm</font>, and "
        "<font face='Courier'>price</font> were converted to int64.",
    ]
    for step in cleaning_steps:
        story.append(Paragraph(step, styles["bullet"], bulletText="\u2022"))

    # ── 4. MISSING DATA ─────────────────────────────────────────────
    story.append(Paragraph("4. Missing Data Management", styles["h1"]))
    story.append(section_hr())
    story.append(Paragraph(
        "Missing values were assessed across all columns. The table below "
        "shows columns where '?' placeholders were found:",
        styles["body"],
    ))
    miss_data = [
        ["Column", "Missing Values", "Action"],
        ["normalized-losses", "41", "Column dropped"],
        ["num-of-doors", "2", "Row dropped"],
        ["bore", "4", "Row dropped"],
        ["stroke", "4", "Row dropped"],
        ["horsepower", "2", "Row dropped"],
        ["peak-rpm", "2", "Row dropped"],
        ["price", "4", "Row dropped"],
    ]
    story.append(stat_table(miss_data,
                            [38 * mm, 30 * mm, 30 * mm], styles))
    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(
        "All rows containing at least one missing value were removed from the "
        "dataset. This reduced the total number of records from 205 to 193 "
        "(a loss of 12 rows, or roughly 5.9% of the data). This approach was "
        "chosen because the number of affected rows was small relative to the "
        "total dataset size, and imputation could introduce bias for features "
        "like price and horsepower where accurate values are critical for "
        "analysis.",
        styles["body"],
    ))
    story.append(Paragraph(
        "Note that the <font face='Courier'>normalized-losses</font> column "
        "had the highest proportion of missing values (41 out of 205, or "
        "20%), but since this column was dropped during cleaning, those "
        "missing values did not contribute to the row removal count.",
        styles["body"],
    ))

    # ── 5. DATA STORIES AND VISUALISATIONS ───────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("5. Data Stories and Visualisations",
                           styles["h1"]))
    story.append(section_hr())

    # --- 5.1 Price Distribution ---
    story.append(Paragraph("5.1 Price Distribution", styles["h2"]))
    story.append(Paragraph(
        "Before diving into specific questions, it is useful to understand "
        "the overall distribution of automobile prices in the dataset. The "
        "histogram below shows that prices are right-skewed, with the "
        "majority of vehicles priced below $20,000 and a smaller number of "
        "luxury vehicles extending the tail towards $45,000.",
        styles["body"],
    ))
    story.append(Paragraph(
        "The mean price is approximately $13,207, while the median is "
        "$10,295. This gap between mean and median confirms the positive skew "
        "caused by a handful of expensive luxury cars pulling the average "
        "upward.",
        styles["body"],
    ))
    add_image(story, "01_price_distribution.png",
              "Figure 1: Distribution of automobile prices with mean and "
              "median markers.", styles)

    # --- 5.2 Most Expensive vs Cheapest ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.2 Most Expensive vs Cheapest Cars", styles["h2"]))
    story.append(Paragraph(
        "The five most expensive cars in the dataset are dominated by "
        "Mercedes-Benz, BMW, and Porsche, with prices ranging from $36,880 to "
        "$45,400. The five cheapest are all hatchbacks from manufacturers "
        "like Subaru, Chevrolet, Mazda, Toyota, and Mitsubishi, priced "
        "between $5,118 and $5,389.",
        styles["body"],
    ))

    # Top 5 table
    top5_data = [
        ["Rank", "Make", "Body Style", "Price", "City MPG", "Hwy MPG"],
        ["1", "Mercedes-Benz", "Hardtop", "$45,400", "14", "16"],
        ["2", "BMW", "Sedan", "$41,315", "16", "22"],
        ["3", "Mercedes-Benz", "Sedan", "$40,960", "14", "16"],
        ["4", "Porsche", "Convertible", "$37,028", "17", "25"],
        ["5", "BMW", "Sedan", "$36,880", "15", "20"],
    ]
    story.append(stat_table(top5_data,
                            [14 * mm, 32 * mm, 28 * mm, 22 * mm,
                             22 * mm, 22 * mm], styles))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(
        "The chart below compares fuel economy between the most expensive and "
        "cheapest vehicles. Cheaper cars average 40.0 highway MPG compared to "
        "just 19.8 for the most expensive, meaning budget vehicles are "
        "roughly twice as fuel efficient. This is expected, as expensive cars "
        "tend to prioritise performance and engine power over economy.",
        styles["body"],
    ))
    add_image(story, "02_expensive_vs_cheap.png",
              "Figure 2: Fuel economy comparison between the most expensive "
              "and cheapest cars.", styles)

    # --- 5.3 Fuel Efficiency by Manufacturer ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.3 Fuel Efficiency by Manufacturer", styles["h2"]))
    story.append(Paragraph(
        "To determine which manufacturer builds the most fuel-efficient "
        "vehicles, we calculated the average highway MPG for each "
        "manufacturer's cars in the dataset.",
        styles["body"],
    ))
    story.append(Paragraph(
        "Chevrolet leads with an average of 46.3 highway MPG, though this is "
        "based on only three models in the dataset (all small, economical "
        "hatchbacks). Honda follows at 35.5 MPG with a much larger sample of "
        "13 models, making it arguably the most consistently efficient brand. "
        "Volkswagen (34.9 MPG), Dodge (34.6 MPG), and Plymouth (34.1 MPG) "
        "round out the top five.",
        styles["body"],
    ))
    story.append(Paragraph(
        "At the bottom of the efficiency rankings are luxury and performance "
        "brands: Jaguar (21.0 MPG), Porsche (27.5 MPG), and Mercedes-Benz "
        "(24.4 MPG). This pattern reinforces the inverse relationship between "
        "vehicle price/performance and fuel economy.",
        styles["body"],
    ))
    add_image(story, "03_avg_mpg_by_make.png",
              "Figure 3: Average highway fuel efficiency by manufacturer.",
              styles)

    # --- 5.4 Largest Engines ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.4 Largest Engine Capacities", styles["h2"]))
    story.append(Paragraph(
        "Sorting the dataset by engine size reveals that Jaguar and "
        "Mercedes-Benz dominate the top positions. The largest engine in the "
        "dataset belongs to a Jaguar sedan at 326 cubic inches, followed by "
        "two Mercedes-Benz models at 308 and 304 cubic inches respectively.",
        styles["body"],
    ))
    story.append(Paragraph(
        "BMW also features prominently with three models using 209 cubic inch "
        "engines. These large-engine vehicles are consistently among the most "
        "expensive in the dataset, suggesting a strong link between engine "
        "size and price premium.",
        styles["body"],
    ))
    add_image(story, "04_largest_engines.png",
              "Figure 4: Top 10 vehicles ranked by engine size.", styles)

    # --- 5.5 Models per Manufacturer ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.5 Car Models per Manufacturer", styles["h2"]))
    story.append(Paragraph(
        "Toyota has by far the most representation in the dataset with 32 "
        "models, nearly double the next closest manufacturer (Nissan with "
        "18). This is followed by Honda and Mitsubishi (13 each), and a "
        "cluster of manufacturers with 11\u201312 models including Mazda, "
        "Subaru, Volkswagen, Peugot, and Volvo.",
        styles["body"],
    ))
    story.append(Paragraph(
        "At the other end, Mercury has only a single model, and Isuzu has "
        "just two. The distribution reflects the dataset's focus on the "
        "mid-1980s market, where Japanese manufacturers had a particularly "
        "strong presence in terms of model variety.",
        styles["body"],
    ))
    add_image(story, "05_models_per_make.png",
              "Figure 5: Number of car models per manufacturer in the "
              "dataset.", styles)

    # --- 5.6 Body Style ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.6 Body Style Distribution", styles["h2"]))
    story.append(Paragraph(
        "The dataset is dominated by sedans (49.7%) and hatchbacks (32.6%), "
        "which together account for over 82% of all vehicles. Wagons make up "
        "13.0%, while hardtops (4.1%) and convertibles (3.1%) are relatively "
        "rare. This distribution is typical of the automotive market of the "
        "era, where practical body styles were far more common than specialty "
        "configurations.",
        styles["body"],
    ))
    add_image(story, "06_body_style_pie.png",
              "Figure 6: Distribution of body styles in the dataset.",
              styles, width=120 * mm, height=120 * mm)

    # --- 5.7 Engine Size vs Price ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.7 Engine Size vs Price Relationship", styles["h2"]))
    story.append(Paragraph(
        "The scatter plot below explores the relationship between engine size "
        "and price, with each point coloured by horsepower. There is a clear "
        "positive correlation: as engine size increases, price tends to rise "
        "as well. The colour gradient also shows that larger engines "
        "generally produce more horsepower, creating a three-way relationship "
        "between size, power, and cost.",
        styles["body"],
    ))
    story.append(Paragraph(
        "Notably, there is a cluster of affordable vehicles with engine sizes "
        "below 150 cubic inches and prices under $15,000, while vehicles with "
        "engines above 200 cubic inches are almost exclusively priced above "
        "$25,000.",
        styles["body"],
    ))
    add_image(story, "07_engine_vs_price.png",
              "Figure 7: Scatter plot of engine size vs price, coloured by "
              "horsepower.", styles)

    # --- 5.8 Correlation Heatmap ---
    story.append(PageBreak())
    story.append(Paragraph(
        "5.8 Correlation Analysis", styles["h2"]))
    story.append(Paragraph(
        "A correlation heatmap of all numerical features reveals several "
        "notable relationships. The strongest positive correlations with "
        "price are engine size (0.87), curb weight (0.83), horsepower (0.81), "
        "and vehicle width (0.75). This indicates that physically larger, "
        "heavier, and more powerful vehicles command higher prices.",
        styles["body"],
    ))
    story.append(Paragraph(
        "Conversely, fuel economy metrics (city-mpg and highway-mpg) show "
        "strong negative correlations with price (\u20130.69 and \u20130.70 "
        "respectively), confirming that more expensive vehicles tend to be "
        "less fuel efficient. City and highway MPG are also highly correlated "
        "with each other (0.97), as expected.",
        styles["body"],
    ))
    add_image(story, "08_correlation_heatmap.png",
              "Figure 8: Pearson correlation heatmap of numerical features.",
              styles, width=160 * mm)

    # ── 6. FINDINGS AND CONCLUSION ───────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("6. Findings and Conclusion", styles["h1"]))
    story.append(section_hr())
    story.append(Paragraph(
        "This exploratory analysis of the automobile dataset yielded several "
        "key insights:",
        styles["body"],
    ))
    conclusions = [
        "<b>Price vs fuel economy trade-off:</b> The most expensive cars "
        "average roughly half the fuel efficiency of the cheapest ones. "
        "Consumers looking for value in terms of running costs will find it "
        "in budget hatchbacks rather than luxury sedans.",
        "<b>Chevrolet and Honda lead in efficiency:</b> While Chevrolet's "
        "small sample inflates its average, Honda stands out as the most "
        "consistently fuel-efficient manufacturer across a large range of "
        "models.",
        "<b>Engine size drives price:</b> Engine size is the single strongest "
        "predictor of price (r = 0.87), followed closely by curb weight and "
        "horsepower. Luxury brands like Jaguar, Mercedes-Benz, and BMW "
        "dominate both the largest-engine and highest-price categories.",
        "<b>Toyota dominates the dataset:</b> With 32 models, Toyota has the "
        "widest range of offerings, reflecting the brand's strategy of "
        "covering multiple market segments from economical to mid-range "
        "vehicles.",
        "<b>Sedans and hatchbacks prevail:</b> Over 82% of vehicles fall into "
        "these two body styles, reflecting mainstream consumer preferences of "
        "the period.",
        "<b>Strong multicollinearity exists:</b> Several features are highly "
        "correlated (e.g. engine size, curb weight, horsepower, and price all "
        "move together), which is an important consideration for any "
        "predictive modelling that might follow this analysis.",
    ]
    for c in conclusions:
        story.append(Paragraph(c, styles["bullet"], bulletText="\u2022"))

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(
        "Overall, the dataset paints a clear picture of the automotive "
        "market: practical, efficient vehicles from Japanese manufacturers "
        "offer the best value, while European luxury brands command premium "
        "prices driven primarily by engine size and power. These patterns "
        "provide a solid foundation for further predictive analysis or "
        "consumer-focused recommendations.",
        styles["body"],
    ))

    # ── Build ────────────────────────────────────────────────────────
    doc.build(
        story,
        onFirstPage=cover_page,
        onLaterPages=normal_page,
    )
    print(f"Report saved to {OUTPUT_PDF}")


if __name__ == "__main__":
    build_report()
