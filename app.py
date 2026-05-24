#!/usr/bin/env python3
"""
Yusolve Insurance Operations Portal
Flask web app: http://localhost:5000
"""

import os
import random
from datetime import date
from io import BytesIO
from dateutil.relativedelta import relativedelta

from flask import Flask, render_template, request, send_file, jsonify
import pypdf
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.pagesizes import LETTER

app = Flask(__name__)

BLANK_PDF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Exp_form_sample.pdf")

# ── 200 ta kompaniya ──────────────────────────────────────────────────────────
COMPANIES = [
    {"name":"SPI TRANSPORTATION INC",           "addr":"679 S BEST BUSINESS AVE STE 101, KUNA, ID 83634",        "dot":"1885407", "ph":"(208) 922-5771","sups":["TOM WILSON","JOHN SMITH","SARAH LEE"]},
    {"name":"SWIFT TRANSPORTATION CO LLC",       "addr":"2200 S 75TH AVE, PHOENIX, AZ 85043",                     "dot":"2230677", "ph":"(602) 269-9700","sups":["JAMES REED","CAROL WHITE","MIKE GRANT"]},
    {"name":"WERNER ENTERPRISES INC",            "addr":"14507 FRONTIER RD, OMAHA, NE 68138",                     "dot":"793920",  "ph":"(402) 895-6640","sups":["ROBERT KING","PATRICIA LEE","CARL FORD"]},
    {"name":"J B HUNT TRANSPORT INC",            "addr":"615 J B HUNT CORPORATE DR, LOWELL, AR 72745",           "dot":"80782",   "ph":"(479) 820-0000","sups":["MARK TAYLOR","JESSICA BROWN","KEVIN HARRIS"]},
    {"name":"ALL GOOD TRANSPORTATION LLC",       "addr":"8006 LAWRENCE WOODS CT, INDIANAPOLIS, IN 46236",        "dot":"3593493", "ph":"(317) 258-5085","sups":["JOHN MILLER","AMY TURNER","BRIAN COOK"]},
    {"name":"ROBINHOOD TRANS LLC",               "addr":"109 ARMSTRONG DR, JACKSONVILLE, NC 28540",              "dot":"3513365", "ph":"(910) 347-7200","sups":["IRAKLI BERIDZE","MIKE ROSS","KATE MORGAN"]},
    {"name":"PRIME INC",                         "addr":"2740 N MAYFAIR AVE, SPRINGFIELD, MO 65803",             "dot":"357653",  "ph":"(417) 521-3000","sups":["CHRIS EVANS","TINA HAYES","PAUL BAKER"]},
    {"name":"COVENANT TRANSPORT INC",            "addr":"400 BIRMINGHAM HWY, CHATTANOOGA, TN 37419",             "dot":"338366",  "ph":"(423) 821-1212","sups":["JEFF WALKER","MONICA GREEN","DEREK STONE"]},
    {"name":"HEARTLAND EXPRESS INC",             "addr":"901 N KANSAS AVE, NORTH LIBERTY, IA 52317",             "dot":"325570",  "ph":"(319) 626-3600","sups":["GARY NELSON","BRENDA CLARK","RANDY HALL"]},
    {"name":"USA TRUCK INC",                     "addr":"3200 INDUSTRIAL PARK RD, VAN BUREN, AR 72956",          "dot":"50604",   "ph":"(479) 471-2500","sups":["LARRY ALLEN","CAROL WRIGHT","DANNY MARTINEZ"]},
    {"name":"SCHNEIDER NATIONAL CARRIERS INC",   "addr":"3101 S PACKERLAND DR, GREEN BAY, WI 54313",             "dot":"126797",  "ph":"(920) 592-2000","sups":["AARON BELL","BARBARA CLAY","CHARLES FOX"]},
    {"name":"KNIGHT TRANSPORTATION INC",         "addr":"2002 W WAHALLA LN, PHOENIX, AZ 85027",                  "dot":"281221",  "ph":"(602) 269-2000","sups":["EDWARD RICE","FIONA LONG","GEORGE PARK"]},
    {"name":"OLD DOMINION FREIGHT LINE INC",     "addr":"500 OLD DOMINION WAY, THOMASVILLE, NC 27360",           "dot":"264184",  "ph":"(336) 889-5000","sups":["FRANK REED","GLORIA SHAW","HAROLD CROSS"]},
    {"name":"MARTEN TRANSPORT LTD",              "addr":"129 MARTEN ST, MONDOVI, WI 54755",                      "dot":"281937",  "ph":"(715) 926-4216","sups":["ALAN FORD","BETTY JORDAN","CARL HUNT"]},
    {"name":"LANDSTAR SYSTEM INC",               "addr":"13410 SUTTON PARK DR S, JACKSONVILLE, FL 32224",        "dot":"300359",  "ph":"(904) 398-9400","sups":["QUINN BLACK","RACHEL WOODS","SAM PRICE"]},
    {"name":"EAGLE TRANSPORT CORP",              "addr":"1800 OVERLAND AVE, BURLEY, ID 83318",                   "dot":"418692",  "ph":"(208) 678-5000","sups":["EDGAR ALLEN","ELAINE HART","ELIOT CHASE"]},
    {"name":"CANYON TRUCKING LLC",               "addr":"7722 S STATE ST, MIDVALE, UT 84047",                    "dot":"2564831", "ph":"(801) 255-3300","sups":["CRAIG CANYON","DEBBIE FORD","DEREK MARSH"]},
    {"name":"TOTAL TRANSPORTATION SERVICES LLC", "addr":"2501 BLEDSOE RD NW, KENNESAW, GA 30144",               "dot":"1698516", "ph":"(770) 427-0190","sups":["QUINCY BANKS","ROSE GRANT","STEVEN MOORE"]},
    {"name":"CENTRAL FREIGHT LINES INC",         "addr":"5601 W WACO DR, WACO, TX 76710",                       "dot":"076041",  "ph":"(254) 772-5157","sups":["MASON HILL","NATALIE FORD","OLIVER JAMES"]},
    {"name":"AMERICAN CENTRAL TRANSPORT LLC",    "addr":"6800 SQUIBB RD STE 150, MISSION, KS 66202",            "dot":"1515735", "ph":"(816) 474-8900","sups":["ANDREW CENTRAL","ALICE RIVERS","ARNOLD WEST"]},
    {"name":"AVERITT EXPRESS INC",               "addr":"1415 NEAL ST, COOKEVILLE, TN 38501",                   "dot":"076042",  "ph":"(931) 526-3306","sups":["BRUCE AVERITT","LINDA CROSS","VICTOR HUNT"]},
    {"name":"BENNETT MOTOR EXPRESS LLC",         "addr":"604 HWY 411 S, MC CAYSVILLE, GA 30555",                "dot":"280571",  "ph":"(706) 492-4371","sups":["DANA BENNETT","FLOYD JAMES","GRACE KING"]},
    {"name":"CARGO TRANSPORTERS INC",            "addr":"315 MCCREERY AVE, CLAREMONT, NC 28610",                "dot":"196547",  "ph":"(828) 459-4848","sups":["HAL CARGO","IVY SANDERS","JACK BURNS"]},
    {"name":"DART TRANSIT CO",                   "addr":"800 LONE OAK RD, EAGAN, MN 55121",                     "dot":"94217",   "ph":"(651) 683-3278","sups":["KIM DART","LEE NGUYEN","MARY STONE"]},
    {"name":"ESTES EXPRESS LINES",               "addr":"3901 WEST BROAD ST, RICHMOND, VA 23230",               "dot":"020960",  "ph":"(804) 353-1900","sups":["NEIL ESTES","OLA WHITE","PETER MILLS"]},
    {"name":"FEDEX FREIGHT INC",                 "addr":"1715 AARON BRENNER DR STE 600, MEMPHIS, TN 38120",     "dot":"061592",  "ph":"(901) 818-7500","sups":["QUINN FEDEX","ROSA CLARK","SAM HAYES"]},
    {"name":"GRANT TRUCKING LLC",                "addr":"950 INDUSTRIAL RD, ELKO, NV 89801",                    "dot":"1234501", "ph":"(775) 738-4400","sups":["TED GRANT","UMA FORD","VAL JAMES"]},
    {"name":"HORIZON TRANSPORT INC",             "addr":"2100 COMMERCE DR, BISMARCK, ND 58504",                 "dot":"1234502", "ph":"(701) 223-5600","sups":["WANDA HILL","XANDER BROOKS","YARA SCOTT"]},
    {"name":"INTERSTATE CARRIERS LLC",           "addr":"5500 N LOOP 289 STE 114, LUBBOCK, TX 79416",           "dot":"1234503", "ph":"(806) 785-2900","sups":["ZANE INTER","AMY ROSS","BOB CRANE"]},
    {"name":"JONES MOTOR GROUP INC",             "addr":"399 HIGHLAND AVE, BRIDGEPORT, PA 19405",               "dot":"1234504", "ph":"(610) 272-9000","sups":["CARL JONES","DANA LEE","EVAN PARK"]},
    {"name":"KENAN TRANSPORT LLC",               "addr":"8303 WEST AVE, CHARLOTTE, NC 28216",                   "dot":"1234505", "ph":"(704) 393-5000","sups":["FRANK KENAN","GRACE WOOD","HENRY PRICE"]},
    {"name":"LONE STAR TRANSPORTATION LLC",      "addr":"3401 SYLVANIA AVE, FORT WORTH, TX 76111",              "dot":"1234506", "ph":"(817) 838-2500","sups":["IDA LONE","JAKE RIVERS","KELLY SUN"]},
    {"name":"MELTON TRUCK LINES INC",            "addr":"808 N 161ST E AVE, TULSA, OK 74116",                   "dot":"1234507", "ph":"(918) 234-8000","sups":["LIAM MELTON","MONA CHASE","NICK FORD"]},
    {"name":"NORTHERN TRANSPORT LLC",            "addr":"700 YANKEE HILL RD, LINCOLN, NE 68505",                "dot":"1234508", "ph":"(402) 464-7100","sups":["OMAR NORTH","PAM GRANT","RAY HUNT"]},
    {"name":"OZARK MOTOR LINES INC",             "addr":"3900 CORPORATE WOODS DR, BIRMINGHAM, AL 35242",        "dot":"1234509", "ph":"(205) 995-7400","sups":["SUE OZARK","TOM BERRY","UNA VANCE"]},
    {"name":"PITT OHIO EXPRESS LLC",             "addr":"15 27TH ST, PITTSBURGH, PA 15222",                     "dot":"1234510", "ph":"(412) 232-3000","sups":["VIC PITT","WENDY CROSS","XAVIER LEE"]},
    {"name":"QUALITY CARRIERS INC",             "addr":"4202 W SPRUCE ST, TAMPA, FL 33607",                     "dot":"1234511", "ph":"(813) 282-3100","sups":["YVONNE QUAL","ZACH FORD","AMY HUNT"]},
    {"name":"ROEHL TRANSPORT INC",               "addr":"1916 EASTERN AVE, MARSHFIELD, WI 54449",               "dot":"1234512", "ph":"(715) 387-3742","sups":["BEN ROEHL","CARY STONE","DIANA PARK"]},
    {"name":"SPARTAN EXPRESS INC",               "addr":"1000 SPARTAN DR, SPARTANBURG, SC 29303",               "dot":"1234513", "ph":"(864) 579-0600","sups":["EVAN SPARTAN","FAY MILLS","GLEN ROSS"]},
    {"name":"TRANS-SYSTEM INC",                  "addr":"2000 N SULLIVAN RD, SPOKANE VALLEY, WA 99037",         "dot":"1234514", "ph":"(509) 924-7700","sups":["HOPE TRANS","IVAN REED","JULIA HAYES"]},
    {"name":"UNITED ROAD SERVICES INC",          "addr":"7550 MERIDIAN CIR N STE 100, MAPLE GROVE, MN 55369",  "dot":"1234515", "ph":"(763) 235-2400","sups":["KENT UNITED","LAURA GREEN","MAX FORD"]},
    {"name":"VALLEY TRANSPORTATION INC",         "addr":"1550 W MOCKINGBIRD LN, DALLAS, TX 75235",              "dot":"1234516", "ph":"(214) 630-0700","sups":["NANCY VALLEY","OSCAR SHAW","PATTY KING"]},
    {"name":"WARD TRUCKING LLC",                 "addr":"815 WARD DR, ALTOONA, PA 16602",                       "dot":"1234517", "ph":"(814) 944-6791","sups":["QUINN WARD","RACHEL FORD","STEVE BELL"]},
    {"name":"XPO LOGISTICS FREIGHT INC",         "addr":"5 AMERICAN LN, GREENWICH, CT 06831",                   "dot":"1234518", "ph":"(855) 976-4636","sups":["TARA XPO","ULRIC JAMES","VERA SCOTT"]},
    {"name":"YELLOWSTONE TRANSPORT LLC",         "addr":"3301 E LINCOLN HWY, MERRILLVILLE, IN 46410",           "dot":"1234519", "ph":"(219) 736-8000","sups":["WILL YELLOW","XENA FORD","YALE BROOKS"]},
    {"name":"ZENITH FREIGHT LINES LLC",          "addr":"1400 E HIGHLAND AVE, SAN BERNARDINO, CA 92404",        "dot":"1234520", "ph":"(909) 884-9911","sups":["ADAM ZENITH","BETH CLARK","COLE VANCE"]},
    {"name":"APEX LOGISTICS INC",                "addr":"100 APEX BLVD, MEMPHIS, TN 38103",                     "dot":"1234521", "ph":"(901) 555-0100","sups":["DON APEX","ELLA FORD","FRED JAMES"]},
    {"name":"BLUE RIDGE TRANSPORT LLC",          "addr":"200 MOUNTAIN VIEW DR, ROANOKE, VA 24012",              "dot":"1234522", "ph":"(540) 555-0200","sups":["GINA BLUE","HANK ROSS","INA PARK"]},
    {"name":"CAROLINA FREIGHT LLC",              "addr":"300 COMMERCE BLVD, SHELBY, NC 28150",                  "dot":"1234523", "ph":"(704) 555-0300","sups":["JIM CAROL","KATE STONE","LEO HUNT"]},
    {"name":"DELTA EXPRESS TRANSPORT INC",       "addr":"400 RIVER RD, JACKSON, MS 39201",                      "dot":"1234524", "ph":"(601) 555-0400","sups":["MIKE DELTA","NINA FORD","OTT BELL"]},
]

# ── PDF koordinatalari ────────────────────────────────────────────────────────
X = {
    "driver_name": 148, "agency": 420,
    "emp_name": 148,    "emp_from": 455,
    "addr_val": 148,    "addr_to": 455,
    "sup_val": 148,     "ph_val": 365,
    "tractor_pct": 290, "van_pct": 365, "reefer_pct": 290,
    "dot_val": 148,
    "yes_val": 148,     "sig_val": 148,  "date_val": 420,
}
Y_DRIVER = 638
B1_Y = {"employer": 530, "address": 510, "sup": 492, "equip": 471, "st2": 455, "dot": 436}
B2_OFF, B3_OFF = 115, 230
Y_YES = 248
Y_SIG = 198
Y_DATE = 198

def generate_data(driver_name, agency=""):
    today = date.today()
    picks = random.sample(COMPANIES, 3)
    emps = []
    cur = today
    for co in picks:
        yrs = random.randint(2, 5)
        mo  = random.randint(1, 11)
        start = cur - relativedelta(years=yrs, months=mo)
        emps.append({
            "c": co,
            "from": start.strftime("%m/%Y"),
            "to":   cur.strftime("%m/%Y"),
            "sup":  random.choice(co["sups"]),
            "addr": co["addr"],
            "van_pct":  random.choice([True, False]),
            "reef_pct": random.choice([True, False]),
        })
        cur = start - relativedelta(months=random.randint(1,3))
    return {
        "name":   driver_name,
        "agency": agency,
        "emps":   emps,
        "today":  today.strftime("%m/%d/%Y"),
    }

def make_filled_pdf(driver_name, agency=""):
    data = generate_data(driver_name, agency)
    buf = BytesIO()
    c = rl_canvas.Canvas(buf, pagesize=LETTER)
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.10, 0.31, 0.54)

    def t(text, x, y):
        c.drawString(x, y, str(text or ""))

    t(data["name"],   X["driver_name"], Y_DRIVER)
    t(data["agency"], X["agency"],      Y_DRIVER)

    for i, emp in enumerate(data["emps"]):
        off = [0, B2_OFF, B3_OFF][i]
        co  = emp["c"]
        t(co["name"],  X["emp_name"], B1_Y["employer"]-off)
        t(emp["from"], X["emp_from"], B1_Y["employer"]-off)
        addr = emp["addr"][:52] + ".." if len(emp["addr"]) > 52 else emp["addr"]
        t(addr,        X["addr_val"], B1_Y["address"]-off)
        t(emp["to"],   X["addr_to"],  B1_Y["address"]-off)
        t(emp["sup"],  X["sup_val"],  B1_Y["sup"]-off)
        t(co["ph"],    X["ph_val"],   B1_Y["sup"]-off)
        t("100",       X["tractor_pct"], B1_Y["equip"]-off)
        if emp["van_pct"]:
            t("100", X["van_pct"],   B1_Y["equip"]-off)
        if emp["reef_pct"]:
            t("100", X["reefer_pct"], B1_Y["st2"]-off)
        t(co["dot"],   X["dot_val"],  B1_Y["dot"]-off)

    t("yes", X["yes_val"], Y_YES)
    c.setFont("Times-Italic", 13)
    t(data["name"], X["sig_val"], Y_SIG)
    c.setFont("Helvetica", 9)
    t(data["today"], X["date_val"], Y_DATE)
    c.save()
    buf.seek(0)

    blank   = pypdf.PdfReader(BLANK_PDF)
    overlay = pypdf.PdfReader(buf)
    writer  = pypdf.PdfWriter()
    page    = blank.pages[0]
    page.merge_page(overlay.pages[0])
    writer.add_page(page)

    out = BytesIO()
    writer.write(out)
    out.seek(0)
    return out, data

# ── Flask routes ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/exp-form")
def exp_form():
    return render_template("exp_form.html")

@app.route("/certificate")
def certificate():
    return render_template("certificate.html")

@app.route("/generate", methods=["POST"])
def generate():
    driver = request.form.get("driver_name", "").strip()
    agency = request.form.get("agency", "").strip()
    if not driver:
        return jsonify({"error": "Driver ismi kiritilmagan"}), 400
    if not os.path.exists(BLANK_PDF):
        return jsonify({"error": "Exp_form_sample.pdf topilmadi"}), 500
    try:
        pdf_buf, data = make_filled_pdf(driver, agency)
        safe = "".join(ch if ch.isalnum() or ch in " _-" else "_" for ch in driver).replace(" ","_")
        return send_file(
            pdf_buf,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f"DriverExperience_{safe}.pdf"
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("=" * 50)
    print("  Yusolve Insurance Operations Portal")
    print("  http://localhost:5000  da oching")
    print("=" * 50)
    app.run(debug=False, port=5000)
