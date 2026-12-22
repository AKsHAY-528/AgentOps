# ============================================================
# AGENTOPS - AUTOMATED PDF REPORT GENERATION
# ============================================================

from datetime import datetime

from reportlab.pdfgen import canvas

from reportlab.lib.pagesizes import A4

from reportlab.lib import colors

from reportlab.lib.utils import ImageReader

from reportlab.lib.styles import ParagraphStyle

from reportlab.platypus import (
    Table,
    TableStyle,
    Paragraph
)

from xml.sax.saxutils import escape

from tools.report_tool import (
    PDF_DIR,
    collect_report_data,
    save_report_data
)

from tools.chart_tool import (
    generate_all_charts,
    verify_charts
)


# ============================================================
# 1. PDF CONFIGURATION
# ============================================================

PAGE_WIDTH, PAGE_HEIGHT = A4

MARGIN = 40

CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN

TOTAL_PAGES = 5

PDF_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# 2. BRAND COLORS
# ============================================================

NAVY = colors.HexColor("#0F172A")

BLUE = colors.HexColor("#2563EB")

LIGHT_BLUE = colors.HexColor("#EFF6FF")

GREEN = colors.HexColor("#15803D")

RED = colors.HexColor("#DC2626")

ORANGE = colors.HexColor("#B45309")

GRAY = colors.HexColor("#475569")

LIGHT_GRAY = colors.HexColor("#F1F5F9")

BORDER = colors.HexColor("#CBD5E1")

WHITE = colors.white


# ============================================================
# 3. GENERATE PDF FILE PATH
# ============================================================

def generate_pdf_path():

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = f"AgentOps_Report_{timestamp}.pdf"

    return PDF_DIR / filename


# ============================================================
# 4. DRAW PAGE HEADER
# ============================================================

def draw_header(pdf, title):

    pdf.setFillColor(NAVY)

    pdf.rect(
        0,
        PAGE_HEIGHT - 65,
        PAGE_WIDTH,
        65,
        fill=1,
        stroke=0
    )

    pdf.setFillColor(WHITE)

    pdf.setFont("Helvetica-Bold", 20)

    pdf.drawString(
        MARGIN,
        PAGE_HEIGHT - 40,
        "AgentOps"
    )

    pdf.setFont("Helvetica", 11)

    pdf.drawRightString(
        PAGE_WIDTH - MARGIN,
        PAGE_HEIGHT - 38,
        title
    )

    pdf.setFillColor(BLUE)

    pdf.rect(
        0,
        PAGE_HEIGHT - 69,
        PAGE_WIDTH,
        4,
        fill=1,
        stroke=0
    )


# ============================================================
# 5. DRAW PAGE FOOTER
# ============================================================

def draw_footer(pdf, page_number, report_date):

    pdf.setStrokeColor(BORDER)

    pdf.setLineWidth(0.7)

    pdf.line(
        MARGIN,
        45,
        PAGE_WIDTH - MARGIN,
        45
    )

    pdf.setFillColor(GRAY)

    pdf.setFont("Helvetica", 9)

    pdf.drawString(
        MARGIN,
        28,
        f"AgentOps | {report_date} | Synthetic Data"
    )

    pdf.drawRightString(
        PAGE_WIDTH - MARGIN,
        28,
        f"Page {page_number} of {TOTAL_PAGES}"
    )


# ============================================================
# 6. DRAW SECTION TITLE
# ============================================================

def draw_section_title(pdf, title, y):

    pdf.setFillColor(NAVY)

    pdf.setFont("Helvetica-Bold", 16)

    pdf.drawString(
        MARGIN,
        y,
        title
    )


# ============================================================
# 7. DRAW WRAPPED PARAGRAPHS
# ============================================================

def draw_paragraph(

    pdf,
    text,
    x,
    y,
    width,
    font_size=11,
    text_color=GRAY

):

    style = ParagraphStyle(

        name="ReportParagraph",

        fontName="Helvetica",

        fontSize=font_size,

        leading=font_size + 5,

        textColor=text_color
    )

    paragraph = Paragraph(
        escape(str(text)),
        style
    )

    _, height = paragraph.wrap(
        width,
        PAGE_HEIGHT
    )

    paragraph.drawOn(
        pdf,
        x,
        y - height
    )

    return y - height


# ============================================================
# 8. DRAW KPI CARDS
# ============================================================

def draw_kpi_card(

    pdf,
    x,
    y,
    width,
    height,
    title,
    value,
    accent_color

):

    pdf.setFillColor(LIGHT_GRAY)

    pdf.setStrokeColor(BORDER)

    pdf.roundRect(

        x,
        y,
        width,
        height,
        8,

        fill=1,
        stroke=1
    )

    pdf.setFillColor(accent_color)

    pdf.roundRect(

        x,
        y,
        5,
        height,
        2,

        fill=1,
        stroke=0
    )

    pdf.setFillColor(GRAY)

    pdf.setFont("Helvetica", 10)

    pdf.drawString(
        x + 15,
        y + height - 22,
        title
    )

    pdf.setFillColor(accent_color)

    pdf.setFont("Helvetica-Bold", 21)

    pdf.drawString(
        x + 15,
        y + 15,
        str(value)
    )


# ============================================================
# 9. INSERT CHART INTO PDF
# ============================================================

def draw_chart(

    pdf,
    image_path,
    top_y,
    max_width=CONTENT_WIDTH,
    max_height=260

):

    if not image_path.exists():

        raise FileNotFoundError(
            f"Chart not found: {image_path}"
        )

    image = ImageReader(
        str(image_path)
    )

    original_width, original_height = image.getSize()

    scale = min(

        max_width / original_width,

        max_height / original_height
    )

    image_width = original_width * scale

    image_height = original_height * scale

    x = (PAGE_WIDTH - image_width) / 2

    y = top_y - image_height

    pdf.drawImage(

        image,

        x,
        y,

        width=image_width,

        height=image_height,

        preserveAspectRatio=True,

        mask="auto"
    )

    return y


# ============================================================
# 10. PAGE 1 - EXECUTIVE SUMMARY
# ============================================================

def create_summary_page(pdf, report_data):

    metadata = report_data["metadata"]

    database = report_data["database"]

    predictions = report_data["predictions"]

    overall = database["overall_performance"][0]

    risk = predictions["risk_summary"]

    delayed_value = database["delayed_order_value"][0]

    draw_header(
        pdf,
        "BUSINESS INTELLIGENCE"
    )

    pdf.setFillColor(NAVY)

    pdf.setFont("Helvetica-Bold", 27)

    pdf.drawString(
        MARGIN,
        715,
        "Business Operations Report"
    )

    pdf.setFont("Helvetica", 12)

    pdf.setFillColor(GRAY)

    pdf.drawString(
        MARGIN,
        687,
        "Delivery Analytics and Machine Learning Insights"
    )

    pdf.setFont("Helvetica", 10)

    pdf.drawString(

        MARGIN,
        660,

        f"Generated on {metadata['report_date']} "
        f"at {metadata['report_time']}"
    )

    draw_section_title(
        pdf,
        "Executive Summary",
        615
    )

    summary = (

        f"The historical dataset contains "
        f"{overall['total_delivered']:,} delivered orders. "

        f"Of these, {overall['delayed_orders']:,} "
        f"experienced delays, resulting in a historical "
        f"delay rate of {overall['delay_percentage']:.2f}%. "

        f"The machine learning model evaluated "
        f"{risk['total_pending_orders']:,} pending orders "
        f"and flagged {risk['total_flagged_orders']:,} "
        f"for operational attention."

    )

    draw_paragraph(

        pdf,
        summary,
        MARGIN,
        595,
        CONTENT_WIDTH
    )

    draw_section_title(
        pdf,
        "Key Performance Indicators",
        500
    )

    card_width = (CONTENT_WIDTH - 15) / 2

    card_height = 70

    second_column = MARGIN + card_width + 15

    draw_kpi_card(

        pdf,
        MARGIN,
        410,
        card_width,
        card_height,

        "Delivered Orders",

        f"{overall['total_delivered']:,}",

        BLUE
    )

    draw_kpi_card(

        pdf,
        second_column,
        410,
        card_width,
        card_height,

        "Historical Delay Rate",

        f"{overall['delay_percentage']:.2f}%",

        RED
    )

    draw_kpi_card(

        pdf,
        MARGIN,
        325,
        card_width,
        card_height,

        "Pending Orders",

        f"{risk['total_pending_orders']:,}",

        BLUE
    )

    draw_kpi_card(

        pdf,
        second_column,
        325,
        card_width,
        card_height,

        "High-Risk Orders",

        f"{risk['high_risk_orders']:,}",

        RED
    )

    draw_kpi_card(

        pdf,
        MARGIN,
        240,
        card_width,
        card_height,

        "Flagged Order Rate",

        f"{risk['flagged_order_percentage']:.2f}%",

        ORANGE
    )

    draw_kpi_card(

        pdf,
        second_column,
        240,
        card_width,
        card_height,

        "Average Predicted Risk",

        f"{risk['average_risk_percentage']:.2f}%",

        BLUE
    )

    draw_section_title(
        pdf,
        "Order Value Overview",
        200
    )

    financial_summary = (

        f"Historical delayed orders represent a total "
        f"order value of INR "
        f"{delayed_value['total_order_value']:,.2f}. "

        f"Currently flagged pending orders represent "
        f"INR {risk['flagged_order_value']:,.2f}, "
        f"including INR {risk['high_risk_order_value']:,.2f} "
        f"in high-risk orders."

    )

    draw_paragraph(

        pdf,
        financial_summary,
        MARGIN,
        180,
        CONTENT_WIDTH
    )

    draw_paragraph(

        pdf,

        "Order values represent transaction amounts. "
        "Actual financial losses have not been measured. "
        "Predictions are estimates based on synthetic data.",

        MARGIN,
        105,
        CONTENT_WIDTH,

        font_size=9
    )

    draw_footer(
        pdf,
        1,
        metadata["report_date"]
    )

    pdf.showPage()


# ============================================================
# 11. PAGE 2 - DELIVERY PERFORMANCE
# ============================================================

def create_delivery_page(

    pdf,
    report_data,
    chart_paths

):

    database = report_data["database"]

    cities = database["city_performance"]

    partners = database["partner_performance"]

    worst_city = max(
        cities,
        key=lambda row: row["delay_percentage"]
    )

    best_city = min(
        cities,
        key=lambda row: row["delay_percentage"]
    )

    worst_partner = max(
        partners,
        key=lambda row: row["delay_percentage"]
    )

    best_partner = min(
        partners,
        key=lambda row: row["delay_percentage"]
    )

    draw_header(
        pdf,
        "DELIVERY PERFORMANCE"
    )

    draw_section_title(
        pdf,
        "01   City Performance",
        735
    )

    draw_chart(

        pdf,
        chart_paths["city_performance"],
        715,
        max_height=245
    )

    city_insight = (

        f"{worst_city['customer_city']} recorded the highest "
        f"delay rate at {worst_city['delay_percentage']:.2f}%. "

        f"{best_city['customer_city']} recorded the lowest "
        f"delay rate at {best_city['delay_percentage']:.2f}%."

    )

    draw_paragraph(

        pdf,
        city_insight,
        MARGIN,
        455,
        CONTENT_WIDTH
    )

    draw_section_title(
        pdf,
        "02   Delivery Partner Performance",
        390
    )

    draw_chart(

        pdf,
        chart_paths["partner_performance"],
        370,
        max_height=235
    )

    partner_insight = (

        f"{worst_partner['delivery_partner']} recorded the "
        f"highest delay rate at "
        f"{worst_partner['delay_percentage']:.2f}%. "

        f"{best_partner['delivery_partner']} recorded the "
        f"lowest rate at "
        f"{best_partner['delay_percentage']:.2f}%."

    )

    draw_paragraph(

        pdf,
        partner_insight,
        MARGIN,
        120,
        CONTENT_WIDTH
    )

    draw_footer(

        pdf,
        2,
        report_data["metadata"]["report_date"]
    )

    pdf.showPage()


# ============================================================
# 12. PAGE 3 - OPERATIONAL ANALYSIS
# ============================================================

def create_operational_page(

    pdf,
    report_data,
    chart_paths

):

    database = report_data["database"]

    weather = database["weather_performance"]

    warehouse = database["warehouse_performance"]

    worst_weather = max(

        weather,

        key=lambda row: row["delay_percentage"]
    )

    worst_warehouse = max(

        warehouse,

        key=lambda row: row["delay_percentage"]
    )

    draw_header(
        pdf,
        "OPERATIONAL ANALYSIS"
    )

    draw_section_title(
        pdf,
        "03   Weather Conditions",
        735
    )

    draw_chart(

        pdf,
        chart_paths["weather_impact"],
        715,
        max_height=245
    )

    weather_insight = (

        f"{worst_weather['weather_condition']} conditions "
        f"had the highest observed delay rate of "
        f"{worst_weather['delay_percentage']:.2f}%. "

        f"Consider additional delivery buffers during "
        f"adverse weather conditions."

    )

    draw_paragraph(

        pdf,
        weather_insight,
        MARGIN,
        455,
        CONTENT_WIDTH
    )

    draw_section_title(
        pdf,
        "04   Warehouse Utilization",
        390
    )

    draw_chart(

        pdf,
        chart_paths["warehouse_performance"],
        370,
        max_height=235
    )

    warehouse_insight = (

        f"The {worst_warehouse['load_category'].lower()} "
        f"warehouse load category recorded a delay rate of "
        f"{worst_warehouse['delay_percentage']:.2f}%. "

        f"Review staffing and dispatch capacity during "
        f"peak utilization."

    )

    draw_paragraph(

        pdf,
        warehouse_insight,
        MARGIN,
        120,
        CONTENT_WIDTH
    )

    draw_footer(

        pdf,
        3,
        report_data["metadata"]["report_date"]
    )

    pdf.showPage()


# ============================================================
# 13. PAGE 4 - ML PREDICTIONS
# ============================================================

def create_prediction_page(

    pdf,
    report_data,
    chart_paths

):

    risk = report_data["predictions"]["risk_summary"]

    draw_header(
        pdf,
        "MACHINE LEARNING INSIGHTS"
    )

    draw_section_title(
        pdf,
        "05   Predicted Risk Distribution",
        735
    )

    draw_chart(

        pdf,
        chart_paths["risk_distribution"],
        715,
        max_height=245
    )

    risk_insight = (

        f"Of {risk['total_pending_orders']:,} pending orders, "
        f"{risk['high_risk_orders']:,} are classified as high "
        f"risk, {risk['medium_risk_orders']:,} as medium risk "
        f"and {risk['low_risk_orders']:,} as low risk."

    )

    draw_paragraph(

        pdf,
        risk_insight,
        MARGIN,
        455,
        CONTENT_WIDTH
    )

    draw_section_title(
        pdf,
        "06   Priority Orders",
        390
    )

    draw_chart(

        pdf,
        chart_paths["top_risk_orders"],
        370,
        max_height=235
    )

    draw_paragraph(

        pdf,

        "Prioritize these orders for manual review. "
        "A high risk score indicates an increased estimated "
        "likelihood of delay. Actual outcomes remain uncertain.",

        MARGIN,
        120,
        CONTENT_WIDTH
    )

    draw_footer(

        pdf,
        4,
        report_data["metadata"]["report_date"]
    )

    pdf.showPage()


# ============================================================
# 14. CREATE PRIORITY ORDERS TABLE
# ============================================================

def draw_orders_table(pdf, orders, top_y):

    table_data = [

        [
            "Order ID",
            "City",
            "Partner",
            "Risk (%)",
            "Risk Level"
        ]
    ]

    sorted_orders = sorted(

        orders,

        key=lambda order: order["risk_percentage"],

        reverse=True
    )

    for order in sorted_orders[:10]:

        table_data.append([

            order["order_id"],

            order["customer_city"],

            order["delivery_partner"],

            f"{order['risk_percentage']:.2f}%",

            order["risk_level"]
        ])

    table = Table(

        table_data,

        colWidths=[
            95,
            115,
            110,
            95,
            100
        ],

        rowHeights=23
    )

    style = TableStyle([

        (
            "BACKGROUND",
            (0, 0),
            (-1, 0),
            NAVY
        ),

        (
            "TEXTCOLOR",
            (0, 0),
            (-1, 0),
            WHITE
        ),

        (
            "FONTNAME",
            (0, 0),
            (-1, 0),
            "Helvetica-Bold"
        ),

        (
            "FONTNAME",
            (0, 1),
            (-1, -1),
            "Helvetica"
        ),

        (
            "FONTSIZE",
            (0, 0),
            (-1, -1),
            9
        ),

        (
            "ALIGN",
            (0, 0),
            (-1, -1),
            "CENTER"
        ),

        (
            "VALIGN",
            (0, 0),
            (-1, -1),
            "MIDDLE"
        ),

        (
            "GRID",
            (0, 0),
            (-1, -1),
            0.4,
            BORDER
        ),

        (
            "ROWBACKGROUNDS",
            (0, 1),
            (-1, -1),
            [WHITE, LIGHT_GRAY]
        )
    ])

    risk_colors = {

        "High": RED,

        "Medium": ORANGE,

        "Low": GREEN
    }

    for row_index, row in enumerate(
        table_data[1:],
        start=1
    ):

        risk_level = row[4]

        style.add(

            "TEXTCOLOR",

            (4, row_index),

            (4, row_index),

            risk_colors.get(
                risk_level,
                GRAY
            )
        )

        style.add(

            "FONTNAME",

            (4, row_index),

            (4, row_index),

            "Helvetica-Bold"
        )

    table.setStyle(style)

    _, table_height = table.wrap(

        CONTENT_WIDTH,

        PAGE_HEIGHT
    )

    table.drawOn(

        pdf,

        MARGIN,

        top_y - table_height
    )

    return top_y - table_height


# ============================================================
# 15. GENERATE OPERATIONAL RECOMMENDATIONS
# ============================================================

def generate_recommendations(report_data):

    database = report_data["database"]

    risk = report_data["predictions"]["risk_summary"]

    worst_city = max(

        database["city_performance"],

        key=lambda row: row["delay_percentage"]
    )

    worst_partner = max(

        database["partner_performance"],

        key=lambda row: row["delay_percentage"]
    )

    worst_weather = max(

        database["weather_performance"],

        key=lambda row: row["delay_percentage"]
    )

    recommendations = [

        (
            f"Prioritize manual review of "
            f"{risk['high_risk_orders']:,} high-risk "
            f"pending orders."
        ),

        (
            f"Monitor {risk['medium_risk_orders']:,} "
            f"medium-risk orders for emerging delivery issues."
        ),

        (
            f"Review delivery operations in "
            f"{worst_city['customer_city']}, which recorded "
            f"a {worst_city['delay_percentage']:.2f}% delay rate."
        ),

        (
            f"Investigate the performance of "
            f"{worst_partner['delivery_partner']} before "
            f"adjusting courier allocation."
        ),

        (
            f"Consider delivery contingency plans during "
            f"{worst_weather['weather_condition'].lower()} "
            f"conditions."
        ),

        (
            "Compare future prediction scores with actual "
            "delivery outcomes to monitor model performance."
        )
    ]

    return recommendations


# ============================================================
# 16. PAGE 5 - ACTION PLAN
# ============================================================

def create_recommendations_page(pdf, report_data):

    draw_header(
        pdf,
        "OPERATIONAL ACTION PLAN"
    )

    draw_section_title(
        pdf,
        "07   Priority Orders for Review",
        735
    )

    orders = report_data["predictions"]["top_risk_orders"]

    draw_orders_table(

        pdf,
        orders,
        710
    )

    draw_section_title(
        pdf,
        "08   Recommended Actions",
        420
    )

    recommendations = generate_recommendations(
        report_data
    )

    y = 395

    for index, recommendation in enumerate(
        recommendations,
        start=1
    ):

        pdf.setFillColor(BLUE)

        pdf.setFont("Helvetica-Bold", 11)

        pdf.drawString(
            MARGIN,
            y - 11,
            f"{index:02d}."
        )

        y = draw_paragraph(

            pdf,

            recommendation,

            MARGIN + 30,

            y,

            CONTENT_WIDTH - 30,

            font_size=11
        )

        y -= 13

    pdf.setFillColor(LIGHT_BLUE)

    pdf.roundRect(

        MARGIN,
        65,
        CONTENT_WIDTH,
        65,
        8,

        fill=1,
        stroke=0
    )

    draw_paragraph(

        pdf,

        "Model limitations: Results are based on synthetic "
        "data and machine learning estimates. Validate "
        "predictions against real operational outcomes before "
        "automating business decisions.",

        MARGIN + 12,
        118,
        CONTENT_WIDTH - 24,

        font_size=9,

        text_color=NAVY
    )

    draw_footer(

        pdf,
        5,
        report_data["metadata"]["report_date"]
    )

    pdf.showPage()


# ============================================================
# 17. GENERATE COMPLETE PDF REPORT
# ============================================================

def generate_pdf_report():

    print("\nCollecting latest business data...")

    report_data = collect_report_data()

    save_report_data(report_data)

    print("Business data collected successfully!")

    print("\nGenerating charts...")

    chart_paths = generate_all_charts(
        report_data
    )

    verify_charts(chart_paths)

    output_path = generate_pdf_path()

    pdf = canvas.Canvas(

        str(output_path),

        pagesize=A4,

        pageCompression=1
    )

    pdf.setTitle(
        "AgentOps Business Operations Report"
    )

    pdf.setAuthor("AgentOps")

    pdf.setSubject(
        "Delivery Analytics and ML Risk Predictions"
    )

    print("\nGenerating PDF pages...")

    print("[1/5] Executive summary")

    create_summary_page(

        pdf,
        report_data
    )

    print("[2/5] Delivery performance")

    create_delivery_page(

        pdf,
        report_data,
        chart_paths
    )

    print("[3/5] Operational analysis")

    create_operational_page(

        pdf,
        report_data,
        chart_paths
    )

    print("[4/5] Machine learning predictions")

    create_prediction_page(

        pdf,
        report_data,
        chart_paths
    )

    print("[5/5] Operational recommendations")

    create_recommendations_page(

        pdf,
        report_data
    )

    pdf.save()

    if not output_path.exists():

        raise FileNotFoundError(
            "PDF generation failed."
        )

    file_size = output_path.stat().st_size

    if file_size == 0:

        raise ValueError(
            "Generated PDF is empty."
        )

    result = {

        "status": "success",

        "report_name": output_path.name,

        "report_path": str(output_path),

        "total_pages": TOTAL_PAGES,

        "total_charts": len(chart_paths),

        "file_size_kb": round(
            file_size / 1024,
            2
        ),

        "generated_at":
            report_data["metadata"]["generated_at"]
    }

    return result


# ============================================================
# 18. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 65)

    print("AGENTOPS - AUTOMATED PDF REPORT GENERATION")

    print("=" * 65)

    result = generate_pdf_report()

    print("\n" + "=" * 65)

    print("REPORT GENERATION SUMMARY")

    print("=" * 65)

    for key, value in result.items():

        print(f"{key}: {value}")

    print("\nPDF report generated successfully!")


# ============================================================
# 19. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()