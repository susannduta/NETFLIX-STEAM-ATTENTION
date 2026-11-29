"""Week 4 (Section 5): build the report pages of streamlined.pbix as PBIR JSON.

Usage: python3 build_report_pages.py <input.pbix> <output.pbix>

Replaces Report/definition (pages, visuals, report.json) with:
  1 Executive Pulse | 2 Segment & Geography | 3 Trends & Diagnostics | 4 Decisions & Action
  hidden drill-through page 'Title Details' and hidden tooltip page 'Genre Tooltip'.
Adds a custom theme (StreamingTheme.json). Model (DataModel), DAX queries and TMDL scripts are copied unchanged.
"""
import hashlib, json, sys, zipfile

SRC, DST = sys.argv[1], sys.argv[2]
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json"
PG = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
PM = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json"
RP = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.4.0/schema.json"

NAVY, RED, GREY = "#1F3864", "#E50914", "#6B7280"


def uid(*parts):
    return hashlib.md5("|".join(map(str, parts)).encode()).hexdigest()[:20]


def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, (int, float)):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def col(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def mea(prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": prop}}


def F(spec):
    """'T[Col]' -> column, '[Measure]' -> measure"""
    if spec.startswith("["):
        return mea(spec[1:-1])
    t, c = spec.split("[")
    return col(t, c[:-1])


def proj(spec, active=False):
    f = F(spec)
    ent = "_Measures" if spec.startswith("[") else spec.split("[")[0]
    prop = spec[1:-1] if spec.startswith("[") else spec.split("[")[1][:-1]
    p = {"field": f, "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop}
    if active:
        p["active"] = True
    return p


def color(c):
    return {"solid": {"color": {"expr": {"Literal": {"Value": f"'{c}'"}}}}}


class Page:
    def __init__(self, key, display, **extra):
        self.name = key
        self.display = display
        self.visuals = []
        self.extra = extra
        self.z = 0

    def add(self, vtype, x, y, w, h, roles=None, title=None, objects=None, vco=None,
            sort=None, extra_visual=None, how=None):
        name = uid(self.name, len(self.visuals), vtype)
        visual = {"visualType": vtype}
        if roles:
            qs = {}
            for role, fields in roles.items():
                qs[role] = {"projections": [proj(f, active=(role in ("Category", "Rows", "Values") and not f.startswith("[") and vtype != "tableEx")) for f in fields]}
            visual["query"] = {"queryState": qs}
            if sort:
                field, direction = sort
                visual["query"]["sortDefinition"] = {"sort": [{"field": F(field), "direction": direction}], "isDefaultSort": True}
        if objects:
            visual["objects"] = objects
        v = dict(vco or {})
        if title:
            v.setdefault("title", [{"properties": {"show": lit(True), "text": lit(title)}}])
        if v:
            visual["visualContainerObjects"] = v
        if extra_visual:
            visual.update(extra_visual)
        visual["drillFilterOtherVisuals"] = True
        container = {"$schema": VC, "name": name,
                     "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
                     "visual": visual}
        if how:
            container["howCreated"] = how
        self.z += 1
        self.visuals.append(container)
        return name

    # ---- helpers -------------------------------------------------------
    def text(self, x, y, w, h, runs_by_para, bg=False):
        paras = []
        for para in runs_by_para:
            runs = []
            for r in para:
                if isinstance(r, str):
                    r = (r, {})
                txt, style = r
                st = {"fontSize": "12pt", "color": "#252423"}
                st.update(style)
                runs.append({"value": txt, "textStyle": st})
            paras.append({"textRuns": runs})
        vco = {}
        if not bg:
            vco = {"background": [{"properties": {"show": lit(False)}}],
                   "border": [{"properties": {"show": lit(False)}}]}
        return self.add("textbox", x, y, w, h, objects={"general": [{"properties": {"paragraphs": paras}}]}, vco=vco)

    def header(self, title, subtitle, pages):
        self.text(20, 12, 960, 76, [[(title, {"fontSize": "24pt", "fontWeight": "bold", "color": NAVY})],
                                      [(subtitle, {"fontSize": "11pt", "color": GREY})]])
        # navigation buttons
        x = 1010
        for key, label in pages:
            current = key == self.name
            self.add("actionButton", x, 22, 215, 48,
                     objects={"icon": [{"properties": {"shapeType": lit("blank")}, "selector": {"id": "default"}}],
                              "text": [{"properties": {"show": lit(True)}},
                                       {"properties": {"text": lit(label), "fontColor": color("#FFFFFF" if current else NAVY),
                                                       "fontSize": lit(12), "bold": lit(True)}, "selector": {"id": "default"}}],
                              "fill": [{"properties": {"show": lit(True)}}, {"properties": {"fillColor": color(RED if current else "#FFFFFF"), "transparency": lit(0)},
                                        "selector": {"id": "default"}}],
                              "outline": [{"properties": {"show": lit(True)}}, {"properties": {"lineColor": color(NAVY if not current else RED), "roundEdge": lit(8)},
                                           "selector": {"id": "default"}}]},
                     vco={"visualLink": [{"properties": {"show": lit(True), "type": lit("PageNavigation"), "navigationSection": lit(key)}}]},
                     how="InsertVisualButton")
            x += 225

    def slicer(self, x, y, w, field, title, group):
        return self.add("slicer", x, y, w, 80, roles={"Values": [field]},
                        objects={"data": [{"properties": {"mode": lit("Dropdown")}}],
                                 "header": [{"properties": {"show": lit(True), "text": lit(title)}}]},
                        extra_visual={"syncGroup": {"groupName": group, "fieldChanges": True, "filterChanges": True}})

    def card(self, x, y, w, h, measure, label):
        return self.add("cardVisual", x, y, w, h, roles={"Data": [f"[{measure}]"]},
                        vco={"title": [{"properties": {"show": lit(False)}}]})

    def json(self):
        d = {"$schema": PG, "name": self.name, "displayName": self.display, "displayOption": "FitToPage",
             "height": 1080, "width": 1920}
        d.update(self.extra)
        return d


SCATTER_LABELS = {"categoryLabels": [{"properties": {"show": lit(True)}}]}

NAV = [("ExecutivePulse", "Executive Pulse"), ("SegmentGeography", "Segment & Geography"),
       ("TrendsDiagnostics", "Trends & Diagnostics"), ("DecisionsAction", "Decisions & Action")]
pages = []

# ======================= 1 EXECUTIVE PULSE =============================
p = Page("ExecutivePulse", "Executive Pulse")
p.header("Executive Pulse", "Netflix global Top 10, Jul 2021 – Dec 2025 · How much is watched, what is growing, and which titles drive it", NAV)
p.slicer(20, 96, 300, "Dim_Date[Year]", "Year", "Year")
p.slicer(335, 96, 300, "Dim_Title[Format]", "Format", "Format")
p.slicer(650, 96, 300, "Dim_Title[Language]", "Language", "Language")
p.text(970, 100, 930, 76, [[("How to use: ", {"fontWeight": "bold", "color": NAVY}),
                            "pick a year, format or language; click any chart to cross-filter the page; right-click a title in the table → Drill through → Title Details."]])
cards = [("Total Hours Viewed", "Total hours viewed"), ("Titles Charted", "Titles in the Top 10"),
         ("Non-English Share of Hours", "Non-English share of hours"), ("Avg Country Reach per Title", "Avg countries reached per title"),
         ("Avg IMDb Rating", "Avg IMDb rating"), ("Hours Viewed YoY % (Latest Year)", "Hours viewed YoY (latest year)")]
for i, (m, label) in enumerate(cards):
    p.card(20 + i * 316, 190, 300, 130, m, label)
p.add("lineChart", 20, 335, 1180, 360,
      roles={"Category": ["Dim_Date[Year Month]"], "Y": ["[Total Hours Viewed]"], "Series": ["Netflix_Global[Language]"],
             "Tooltips": ["[Titles Charted]"]},
      title="Monthly hours viewed, English vs non-English", sort=("Dim_Date[Year Month]", "Ascending"))
p.add("donutChart", 1220, 335, 680, 360, roles={"Category": ["Netflix_Global[Category]"], "Y": ["[Total Hours Viewed]"]},
      title="Share of hours by Top 10 category")
p.add("clusteredColumnChart", 20, 710, 620, 355, roles={"Category": ["Dim_Date[Year]"], "Y": ["[Hours Viewed YoY %]"],
                                                         "Tooltips": ["[Total Hours Viewed]", "[Hours Viewed PY]"]},
      title="Hours viewed, year-on-year change", sort=("Dim_Date[Year]", "Ascending"))
p.add("tableEx", 660, 710, 1240, 355,
      roles={"Values": ["Dim_Title[Show Title]", "Dim_Title[Format]", "Dim_Title[Language]", "[Total Hours Viewed]",
                        "[No.1 Weeks]", "[Avg Weeks in Top 10]", "[Avg IMDb Rating]"]},
      title="Top titles by hours viewed (right-click → Drill through for details)", sort=("[Total Hours Viewed]", "Descending"))
pages.append(p)

# ======================= 2 SEGMENT & GEOGRAPHY =========================
p = Page("SegmentGeography", "Segment & Geography")
p.header("Segment & Geography", "Which genres and regions over-index · country charts (94 markets) and IMDb genres", NAV)
p.slicer(20, 96, 300, "Dim_Date[Year]", "Year", "Year")
p.slicer(335, 96, 300, "Dim_Country[Region]", "Region", "Region")
p.slicer(650, 96, 300, "Dim_Title[Format]", "Format", "Format")
p.text(970, 100, 930, 76, [[("Note: ", {"fontWeight": "bold", "color": NAVY}),
                            "a title can carry up to three IMDb genres, so genre totals overlap. 'Local charts only' = titles that charted in countries but never in the global Top 10."]])
p.add("clusteredBarChart", 20, 190, 600, 420, roles={"Category": ["Dim_Country[Region]"], "Y": ["[Non-English Entry Share]"],
                                                      "Tooltips": ["[Country Chart Entries]", "[Local-Only Entry Share]"]},
      title="Non-English share of country chart entries, by region", sort=("[Non-English Entry Share]", "Descending"))
p.add("clusteredBarChart", 640, 190, 600, 875, roles={"Category": ["Dim_Country[Country]"], "Y": ["[Local-Only Entry Share]"],
                                                       "Tooltips": ["[Country Chart Entries]", "[Non-English Entry Share]"]},
      title="Local-only titles' share of chart entries, by country", sort=("[Local-Only Entry Share]", "Descending"))
genre_bar = p.add("clusteredBarChart", 1260, 190, 640, 420, roles={"Category": ["Title_Genre[Genre]"], "Y": ["[Total Hours Viewed]"]},
                  title="Hours viewed by genre (hover for genre profile)", sort=("[Total Hours Viewed]", "Descending"),
                  vco={"visualTooltip": [{"properties": {"show": lit(True), "type": lit("ReportPage"), "section": lit("GenreTooltip")}}]})
p.add("scatterChart", 20, 630, 600, 435,
      roles={"Category": ["Title_Genre[Genre]"], "X": ["[Avg Weeks in Top 10]"], "Y": ["[Avg IMDb Rating]"], "Size": ["[Titles Charted]"]},
      title="Genre staying power vs audience rating (size = titles)", objects=SCATTER_LABELS)
p.add("pivotTable", 1260, 630, 640, 435,
      roles={"Rows": ["Dim_Country[Region]", "Dim_Country[Country]"], "Columns": ["Dim_Title[Format]"], "Values": ["[Non-English Entry Share]"]},
      title="Non-English share of chart entries: region → country × format (expand +)")
pages.append(p)

# ======================= 3 TRENDS & DIAGNOSTICS ========================
p = Page("TrendsDiagnostics", "Trends & Diagnostics")
p.header("Trends & Diagnostics", "How viewing mix and seasonality change over time · Steam game releases as the creator-economy comparison", NAV)
p.slicer(20, 96, 300, "Dim_Date[Year]", "Year", "Year")
p.slicer(335, 96, 300, "Dim_Title[Format]", "Format", "Format")
p.slicer(650, 96, 300, "Steam_Genre[Genre]", "Steam genre", "SteamGenre")
p.text(970, 100, 930, 76, [[("Note: ", {"fontWeight": "bold", "color": NAVY}),
                            "2021 covers Jul–Dec only, so month totals for Jul–Dec include one more year than Jan–Jun. Steam figures use release date on the same calendar."]])
p.add("lineChart", 20, 190, 940, 400, roles={"Category": ["Dim_Date[Year Quarter]"], "Y": ["[Non-English Share of Hours]"],
                                              "Tooltips": ["[Total Hours Viewed]"]},
      title="Non-English share of global hours, by quarter", sort=("Dim_Date[Year Quarter]", "Ascending"))
p.add("clusteredColumnChart", 980, 190, 920, 400, roles={"Category": ["Dim_Date[Month]"], "Y": ["[Total Hours Viewed]"],
                                                          "Tooltips": ["[Titles Charted]"]},
      title="Seasonality: hours viewed by calendar month", sort=("Dim_Date[Month]", "Ascending"))
p.add("lineClusteredColumnComboChart", 20, 610, 620, 455,
      roles={"Category": ["Dim_Date[Year]"], "Y": ["[Steam Games Released]"], "Y2": ["[Steam Positive Review Ratio]"]},
      title="Steam releases (columns) and positive review ratio (line)", sort=("Dim_Date[Year]", "Ascending"))
p.add("clusteredBarChart", 660, 610, 600, 455, roles={"Category": ["Steam_Genre[Genre]"], "Y": ["[Steam Games Released]"],
                                                       "Tooltips": ["[Steam Positive Review Ratio]", "[Steam Median Price]"]},
      title="Steam releases by genre", sort=("[Steam Games Released]", "Descending"))
p.add("clusteredColumnChart", 1280, 610, 620, 455, roles={"Category": ["Steam_Games[Price Tier]"], "Y": ["[Steam Positive Review Ratio]"],
                                                           "Tooltips": ["[Steam Games Released]", "[Steam Estimated Owners]"]},
      title="Steam: positive review ratio by price tier", sort=("[Steam Positive Review Ratio]", "Descending"))
pages.append(p)

# ======================= 4 DECISIONS & ACTION ==========================
p = Page("DecisionsAction", "Decisions & Action")
p.header("Decisions & Action", "Evidence and recommendations for D1 content mix, D2 localisation and D3 release calendar", NAV)
p.slicer(20, 96, 300, "Dim_Date[Year]", "Year", "Year")
p.slicer(335, 96, 300, "Dim_Title[Format]", "Format", "Format")
for i, (m, label) in enumerate([("Hours per Title", "Hours per charted title"), ("Avg IMDb Rating", "Avg IMDb rating"),
                                ("Non-English Entry Share", "Non-English share of chart entries"), ("Avg Weekly Hours", "Avg weekly hours")]):
    p.card(650 + i * 315, 96, 300, 130, m, label)
p.add("scatterChart", 20, 240, 620, 415,
      roles={"Category": ["Title_Genre[Genre]"], "X": ["[Titles Charted]"], "Y": ["[Hours per Title]"], "Size": ["[Total Hours Viewed]"]},
      title="D1 Content mix: genre volume vs hours per title", objects=SCATTER_LABELS)
p.add("clusteredColumnChart", 660, 240, 420, 415, roles={"Category": ["Dim_Title[Rating Band]"], "Y": ["[Hours per Title]"],
                                                          "Tooltips": ["[Titles Charted]", "[Avg Weeks in Top 10]"]},
      title="D1 Hours per title by IMDb rating band", sort=("[Hours per Title]", "Descending"))
p.add("clusteredColumnChart", 1100, 240, 800, 415, roles={"Category": ["Dim_Date[Month]"], "Y": ["[Avg Weekly Hours]"],
                                                           "Tooltips": ["[Titles Charted]"]},
      title="D3 Release calendar: average weekly hours by month", sort=("Dim_Date[Month]", "Ascending"))
p.add("clusteredBarChart", 20, 670, 560, 395, roles={"Category": ["Dim_Country[Country]"], "Y": ["[Non-English Entry Share Change 2022-25 (pp)]"],
                                                      "Tooltips": ["[Non-English Entry Share]", "[Local-Only Entry Share]"]},
      title="D2 Localisation: change in non-English share, 2022→2025", sort=("[Non-English Entry Share Change 2022-25 (pp)]", "Descending"))
p.text(600, 670, 1300, 395, [
    [("Recommendations", {"fontWeight": "bold", "fontSize": "15pt", "color": NAVY})],
    [("R1 Content mix (D1): ", {"fontWeight": "bold", "color": RED, "fontSize": "14pt"}), ("favour series rated 7.0+ in Drama, Fantasy, Romance and Crime. Titles rated 8.0+ average 165m hours vs 32m below 6.0.", {"fontSize": "14pt"})],
    [("R2 Content mix (D1): ", {"fontWeight": "bold", "color": RED, "fontSize": "14pt"}), ("keep non-English TV as a core pillar (31% of 2025 hours) and grow non-English films (7% → 10–11% of hours).", {"fontSize": "14pt"})],
    [("R3 Localisation (D2): ", {"fontWeight": "bold", "color": RED, "fontSize": "14pt"}), ("expand dubbing and local titles in South Asia (India +19 pp, Bangladesh +17 pp, Pakistan +14 pp) and Africa (+7 pp); fund local originals in Japan and Korea, where local-only titles hold 42–50% of slots.", {"fontSize": "14pt"})],
    [("R4 Localisation (D2): ", {"fontWeight": "bold", "color": RED, "fontSize": "14pt"}), ("in Latin America, where the non-English share fell 4 pp, prioritise Spanish/Portuguese dubbing of English-language hits.", {"fontSize": "14pt"})],
    [("R5 Release calendar (D3): ", {"fontWeight": "bold", "color": RED, "fontSize": "14pt"}), ("launch flagship titles in October, December and January (781–838m average weekly hours); use April–August (627–722m) for catalogue and mid-tier releases.", {"fontSize": "14pt"})],
    [("R6 Creator economy (Q6): ", {"fontWeight": "bold", "color": RED, "fontSize": "14pt"}), ("advise game partners to price in paid tiers ($5–29.99: 86% positive, more owners); free-to-play buys reach at 73% positive.", {"fontSize": "14pt"})],
    [("Associations, not causes: Top 10 data only; see the limitations in the report.", {"color": GREY, "fontSize": "10pt"})]], bg=True)
pages.append(p)

# ======================= DRILL-THROUGH: TITLE DETAILS ==================
f_name, b_name, prm = uid("dt", "filter"), uid("dt", "binding"), uid("dt", "param")
p = Page("TitleDetails", "Title Details", visibility="HiddenInViewMode",
         filterConfig={"filters": [{"name": f_name, "field": col("Dim_Title", "Show Title"), "type": "Categorical", "howCreated": "Drillthrough"}]},
         pageBinding={"name": b_name, "type": "Drillthrough", "parameters": [
             {"name": prm, "boundFilter": f_name, "asAggregation": False, "qnaSingleSelectRequired": False,
              "fieldExpr": col("Dim_Title", "Show Title")}]})
p.add("actionButton", 20, 24, 110, 48,
      objects={"icon": [{"properties": {"shapeType": lit("back")}, "selector": {"id": "default"}}]},
      vco={"visualLink": [{"properties": {"show": lit(True), "type": lit("Back")}}]}, how="InsertVisualButton")
p.text(150, 12, 760, 76, [[("Title Details", {"fontSize": "24pt", "fontWeight": "bold", "color": NAVY})],
                           [("Drill-through page: performance of the selected title across weeks and countries", {"color": GREY})]])
p.add("tableEx", 930, 12, 970, 160, roles={"Values": ["Dim_Title[Show Title]", "Dim_Title[Genres]", "Dim_Title[Release Year]", "Dim_Title[Rating Band]", "Dim_Title[Audience Group]"]},
      title="Selected title")
for i, (m, label) in enumerate([("Total Hours Viewed", "Hours viewed"), ("No.1 Weeks", "No.1 weeks"), ("Avg Weeks in Top 10", "Weeks in global Top 10"),
                                ("Countries Reached", "Countries reached"), ("Avg IMDb Rating", "IMDb rating")]):
    p.card(20 + i * 378, 190, 362, 130, m, label)
p.add("clusteredColumnChart", 20, 340, 1100, 725, roles={"Category": ["Netflix_Global[Week]"], "Y": ["[Total Hours Viewed]"]},
      title="Weekly hours viewed (global Top 10)", sort=("Netflix_Global[Week]", "Ascending"))
p.add("clusteredBarChart", 1140, 340, 760, 725, roles={"Category": ["Dim_Country[Country]"], "Y": ["[Rank Points]"],
                                                        "Tooltips": ["[Country Chart Entries]"]},
      title="Rank points by country (11 − weekly rank)", sort=("[Rank Points]", "Descending"))
pages.append(p)

# ======================= TOOLTIP PAGE ==================================
p = Page("GenreTooltip", "Genre Tooltip", visibility="HiddenInViewMode", type="Tooltip", width=480, height=300,
         pageBinding={"name": uid("tt", "binding"), "type": "Tooltip"})
p.extra.update({})
p.text(10, 5, 460, 40, [[("Genre profile", {"fontWeight": "bold", "fontSize": "14pt", "color": NAVY})]])
p.card(10, 50, 145, 110, "Titles Charted", "Titles")
p.card(165, 50, 145, 110, "Hours per Title", "Hours / title")
p.card(320, 50, 145, 110, "Avg IMDb Rating", "IMDb rating")
p.card(10, 170, 220, 110, "Avg Weeks in Top 10", "Avg weeks in Top 10")
p.card(245, 170, 220, 110, "Non-English Share of Hours", "Non-English share")
pages.append(p)

# ======================= THEME + REPORT ================================
theme = {
    "name": "Streaming Pulse",
    "dataColors": ["#E50914", "#1F3864", "#2E75B6", "#F2A900", "#00A3A1", "#7F7F7F", "#9DC3E6", "#B4161B", "#8E7CC3", "#70AD47"],
    "background": "#FFFFFF", "foreground": "#252423", "tableAccent": "#E50914",
    "good": "#2E7D32", "bad": "#C62828", "neutral": "#F2A900",
    "textClasses": {"title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": NAVY},
                    "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 26, "color": NAVY}},
    "visualStyles": {
        "*": {"*": {
            "background": [{"show": True, "color": {"solid": {"color": "#FFFFFF"}}, "transparency": 0}],
            "border": [{"show": True, "color": {"solid": {"color": "#D9DCE1"}}, "radius": 8}],
            "dropShadow": [{"show": False}],
            "subTitle": [{"show": False}],
            "title": [{"show": True, "fontColor": {"solid": {"color": NAVY}}, "fontSize": 12, "bold": True}]}},
        "page": {"*": {"background": [{"color": {"solid": {"color": "#F3F4F6"}}, "transparency": 0}],
                       "outspace": [{"color": {"solid": {"color": "#E5E7EB"}}, "transparency": 0}]}}}}

report = {
    "$schema": RP,
    "themeCollection": {
        "baseTheme": {"name": "Fluent2-CY26SU11", "reportVersionAtImport": {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"}, "type": "SharedResources"},
        "customTheme": {"name": "StreamingTheme.json", "reportVersionAtImport": {"visual": "2.15.0", "report": "3.4.0", "page": "2.3.1"}, "type": "RegisteredResources"}},
    "filterConfig": {"filters": [{
        "name": uid("report", "studyperiod"), "field": col("Dim_Date", "In Study Period"), "type": "Categorical",
        "filter": {"Version": 2, "From": [{"Name": "d", "Entity": "Dim_Date", "Type": 0}],
                   "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "In Study Period"}}],
                                                   "Values": [[{"Literal": {"Value": "true"}}]]}}}]},
        "howCreated": "User"}]},
    "objects": {"section": [{"properties": {"verticalAlignment": {"expr": {"Literal": {"Value": "'Top'"}}}}}]},
    "resourcePackages": [
        {"name": "SharedResources", "type": "SharedResources", "items": [{"name": "Fluent2-CY26SU11", "path": "BaseThemes/Fluent2-CY26SU11.json", "type": "BaseTheme"}]},
        {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "StreamingTheme.json", "path": "StreamingTheme.json", "type": "CustomTheme"}]}],
    "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized", "defaultDrillFilterOtherVisuals": True,
                 "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}}

new_parts = {
    "Report/definition/report.json": report,
    "Report/definition/pages/pages.json": {"$schema": PM, "pageOrder": [pg.name for pg in pages], "activePageName": "ExecutivePulse"},
    "Report/StaticResources/RegisteredResources/StreamingTheme.json": theme,
}
for pg in pages:
    new_parts[f"Report/definition/pages/{pg.name}/page.json"] = pg.json()
    for v in pg.visuals:
        new_parts[f"Report/definition/pages/{pg.name}/visuals/{v['name']}/visual.json"] = v

zin = zipfile.ZipFile(SRC)
zout = zipfile.ZipFile(DST, "w")
inserted = False
for info in zin.infolist():
    n = info.filename
    if n == "SecurityBindings" or n.startswith("Report/definition/pages/") or n in new_parts:
        continue
    data = zin.read(n)
    if n == "[Content_Types].xml":
        data = data.replace(b'<Override PartName="/SecurityBindings" ContentType="" />', b"")
    if n == "DataModel" and not inserted:
        for pn, obj in new_parts.items():
            zout.writestr(zipfile.ZipInfo(pn, date_time=info.date_time), json.dumps(obj, ensure_ascii=False), compress_type=zipfile.ZIP_DEFLATED)
        inserted = True
    zi = zipfile.ZipInfo(n, date_time=info.date_time)
    zi.compress_type = info.compress_type
    zi.external_attr = info.external_attr
    zout.writestr(zi, data)
zout.close()
total = sum(len(pg.visuals) for pg in pages)
print("pages:", [(pg.display, len(pg.visuals)) for pg in pages], "visual containers:", total)
