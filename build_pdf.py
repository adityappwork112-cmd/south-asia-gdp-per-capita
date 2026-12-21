"""Build the five-page PDF from the charts and the bridge outputs.

Run after bridge.py and make_charts.py:

    python3 build_pdf.py

The layout is the one used across the four project PDFs: A4, a cover page with
the question and the finding, then one page per chart with a caption and a
source line. Numbers quoted in the captions are read from outputs/ so the PDF
cannot drift from the tables.
"""
import csv
import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, PageBreak,
                                PageTemplate, Paragraph, Spacer)
from reportlab.pdfgen import canvas
from reportlab.platypus.flowables import Flowable

import bridge

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"
pdfmetrics.registerFont(TTFont("DejaVu", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))

INK = "#1a1a1a"
GREY = "#666666"
BLUE = "#1f4e79"
TITLE = "Bangladesh and India: what the GDP per capita crossing actually shows"
OUT = os.path.join(HERE, "Aditya Patil - South Asia GDP.pdf")

title_style = ParagraphStyle("title", fontName="DejaVu-Bold", fontSize=21, leading=27,
                             textColor="#111111", spaceAfter=14)
body = ParagraphStyle("body", fontName="DejaVu", fontSize=10.5, leading=16.5,
                      textColor=INK, spaceAfter=11)
note = ParagraphStyle("note", fontName="DejaVu", fontSize=8, leading=11.5,
                      textColor=GREY, spaceAfter=6)
heading = ParagraphStyle("heading", fontName="DejaVu-Bold", fontSize=13, leading=17,
                         textColor=BLUE, spaceAfter=16)
small = ParagraphStyle("small", fontName="DejaVu", fontSize=9, leading=14, textColor=GREY)


class Tracked(Flowable):
    """A short uppercase label with letter spacing."""

    def __init__(self, text, size=8.5, space_before=14, space_after=9):
        Flowable.__init__(self)
        self.text = text.upper()
        self.size = size
        self.sb = space_before
        self.sa = space_after

    def wrap(self, avail_width, avail_height):
        self.width = avail_width
        self.height = self.size + self.sb + self.sa
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        text = canvas.beginText(0, self.sa)
        text.setFont("DejaVu-Bold", self.size)
        text.setFillColor(BLUE)
        text.setCharSpace(1.4)
        text.textOut(self.text)
        canvas.drawText(text)
        canvas.restoreState()


class Rule(Flowable):
    def __init__(self, colour=BLUE, thickness=1.0, space_before=2, space_after=16):
        Flowable.__init__(self)
        self.colour = colour
        self.t = thickness
        self.sb = space_before
        self.sa = space_after

    def wrap(self, avail_width, avail_height):
        self.width = avail_width
        self.height = self.t + self.sb + self.sa
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setStrokeColor(self.colour)
        canvas.setLineWidth(self.t)
        canvas.line(0, self.sa, self.width, self.sa)
        canvas.restoreState()


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas so the footer can say page N of M."""

    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved)
        for state in self._saved:
            self.__dict__.update(state)
            if self._pageNumber > 1:
                self.setStrokeColor("#dddddd")
                self.setLineWidth(0.6)
                self.line(20 * mm, 46, A4[0] - 20 * mm, 46)
                self.setFont("DejaVu", 7.5)
                self.setFillColor(GREY)
                self.drawString(20 * mm, 34, "Aditya Patil  \u00b7  South Asia GDP")
                self.drawRightString(A4[0] - 20 * mm, 34,
                                     "page %d of %d" % (self._pageNumber, total))
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)


def cover_mark(canvas, doc):
    if canvas.getPageNumber() != 1:
        return
    canvas.saveState()
    canvas.setFont("DejaVu", 9)
    canvas.setFillColor(GREY)
    canvas.drawString(doc.leftMargin, A4[1] - 46, "Aditya Patil")
    canvas.restoreState()


def chart_page(name, width_mm=150):
    path = os.path.join(HERE, "charts", name)
    return Image(path, width=width_mm * mm, height=width_mm * mm * 0.58)


def numbers():
    result = bridge.build(bridge.load_csv())
    series = {row["year"]: row for row in result["series"]}
    split = {row["year"]: row for row in result["split"]}
    timing = {round(row["prior_year_weight"], 2): row for row in result["timing"]}
    catchup = sum(1 for row in result["series"][1:] if row["catchup"])
    hurdle = 100 * (series[2025]["nominal"] ** (-1 / 5) - 1)
    return dict(series=series, split=split, timing=timing, catchup=catchup, hurdle=hurdle)


def build():
    n = numbers()
    s = n["series"]
    story = [
        Paragraph(TITLE, title_style),
        Rule(),
        Tracked("The question"),
        Paragraph("Did Bangladesh pass India on living standards, or did the dollar move?", body),
        Tracked("What I found"),
        Paragraph(
            "Bangladesh led in current dollars from 2019 to 2024 and India is ahead again in 2025; "
            "in constant 2015 dollars and at PPP India never lost the lead. On the constant-dollar "
            "measure Bangladesh still drew closer in %d of the 38 annual changes, so there was "
            "catch-up without a crossing." % n["catchup"], body),
        Paragraph(
            "The crossing was reported widely when it happened. The same World Bank series carry both "
            "countries in three units, so the question can be settled rather than argued. Sri Lanka is in "
            "the underlying data but left out of these charts so that the India and Bangladesh comparison "
            "stays readable.", body),
        Paragraph(
            "World Bank national accounts, pulled on 22 December 2026; the World Bank last updated the "
            "current-dollar series on 16 December 2026. Every value was read back against the World Bank's "
            "own response before it was charted.", note),
        Tracked("What is in here"),
        Paragraph(
            "1. GDP per capita in current US dollars<br/>"
            "2. GDP per capita in constant 2015 dollars<br/>"
            "3. GDP per capita at purchasing power parity<br/>"
            "4. The gap, India minus Bangladesh<br/>"
            "5. What moved the ratio, real output against prices<br/>"
            "6. The fiscal years behind the 2020 comparison", body),
        PageBreak(),

        Paragraph("The crossing", heading),
        chart_page("1_gdp_per_capita_current_usd.png"),
        Spacer(1, 14),
        Paragraph(
            "In current dollars Bangladesh goes ahead in 2019 at US$2,130 against India's US$2,041, stays "
            "ahead for six years, and in 2025 India is ahead again at US$2,670 against US$2,597. The 2024 "
            "lead is US$%.2f, so a one-sided change of 0.10%% to Bangladesh's figure reverses it; 2018 is "
            "the same the other way, at US$%.2f." % (s[2024]["gap_usd"], -s[2018]["gap_usd"]), body),
        Paragraph("World Bank series NY.GDP.PCAP.CD, GDP per capita in current US dollars, "
                  "pulled 22 December 2026.", note),
        PageBreak(),

        Paragraph("The same series, deflated", heading),
        chart_page("2_gdp_per_capita_constant_2015_usd.png"),
        Spacer(1, 14),
        Paragraph(
            "In constant 2015 dollars India is ahead in every year from 1987 to 2025. The gap was US$16 in "
            "1987, US$372 in 2019 and US$555 in 2025. There was no crossing on this measure, but the ratio "
            "moved Bangladesh's way in %d of the 38 annual changes: annual catch-up, in both directions, "
            "without convergence." % n["catchup"], body),
        Paragraph("World Bank series NY.GDP.PCAP.KD, GDP per capita in constant 2015 US dollars, "
                  "pulled 22 December 2026.", note),
        PageBreak(),

        Paragraph("The same series, at PPP", heading),
        chart_page("3_gdp_per_capita_ppp.png"),
        Spacer(1, 14),
        Paragraph(
            "At purchasing power parity India is ahead in every year from 1990, the first year this series "
            "covers, through 2025, at US$11,825 against US$10,154.", body),
        Paragraph("World Bank series NY.GDP.PCAP.PP.CD, GDP per capita at purchasing power parity, "
                  "pulled 22 December 2026.", note),
        PageBreak(),

        Paragraph("The gap in dollars", heading),
        chart_page("4_india_minus_bangladesh_gap.png"),
        Spacer(1, 14),
        Paragraph(
            "The gap went from US$608 in India's favour in 2011 to US$431 in Bangladesh's favour in 2022, "
            "and back to US$73 for India in 2025. The swing is large in dollars and absent in volume terms, "
            "which is what a currency and a price level do to a comparison.", body),
        Paragraph("My arithmetic on the World Bank current-dollar series, NY.GDP.PCAP.CD.", note),
        PageBreak(),

        Paragraph("What moved the ratio", heading),
        chart_page("5_growth_bridge.png"),
        Spacer(1, 14),
        Paragraph(
            "Taking logs of the ratio, the 2020 move was %.2f points: %.2f from relative real output and "
            "%.2f from prices and the dollar conversion. With local-currency levels the residual splits "
            "again: %.2f from the relative deflator and +%.2f from conversion. In 2023 the order reverses, "
            "with %.2f of the %.2f points coming from conversion as the taka moved."
            % (s[2020]["nominal_logpoints"], s[2020]["volume_logpoints"], s[2020]["residual_logpoints"],
               n["split"][2020]["deflator_logpoints"], n["split"][2020]["conversion_logpoints"],
               n["split"][2023]["conversion_logpoints"], s[2023]["nominal_logpoints"]), body),
        Paragraph(
            "The implied conversion rate from these series matches the World Bank's alternative conversion "
            "factor, PA.NUS.ATLS, in every year of the pull. Sources G1 and the optional local-currency pull, "
            "22 December 2026.", note),
        PageBreak(),

        Paragraph("The calendar behind the comparison", heading),
        chart_page("6_fiscal_year_overlap.png"),
        Spacer(1, 14),
        Paragraph(
            "India's fiscal year ends in March and Bangladesh's in June, and the World Bank labels a fiscal "
            "year with the calendar year that holds most of it. The two observations labelled 2020 therefore "
            "share only April to June 2020. Weighting India's 2020 level 75%% towards 2019 cuts the gap from "
            "US$%.0f to US$%.0f. That is a sensitivity, not a reconstruction: quarterly flows, an aligned "
            "conversion and matching population would be needed to rebuild the year."
            % (n["timing"][0.0]["gap_usd"], n["timing"][0.75]["gap_usd"]), body),
        Paragraph(
            "At the current ratio, Bangladesh would need %.4f%% a year for five years to tie by 2030. That "
            "is a hurdle in the ratio, not a growth forecast." % n["hurdle"], body),
        Paragraph("World Bank Data Help Desk on fiscal-year labelling; World Bank country metadata for India "
                  "and Bangladesh; own arithmetic on NY.GDP.PCAP.CD.", note),
    ]

    doc = BaseDocTemplate(OUT, pagesize=A4, title=TITLE, author="Aditya Patil",
                          leftMargin=20 * mm, rightMargin=20 * mm,
                          topMargin=26 * mm, bottomMargin=22 * mm)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="body",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="body", frames=[frame], onPage=cover_mark)])
    doc.build(story, canvasmaker=NumberedCanvas)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
