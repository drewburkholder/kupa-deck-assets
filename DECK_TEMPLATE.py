#!/usr/bin/env python3
# =====================================================================
# KUPA EXECUTIVE GUIDE - SELF-FETCHING DECK TEMPLATE
# ---------------------------------------------------------------------
# The team attaches ONLY the customer's photos. Everything else is
# fetched automatically:
#   - this template is downloaded by Claude from the asset repo
#   - the Montserrat FONT and BN's brand images download from the repo
#   - the customer's photos are read from the chat uploads
#
# Set KUPA_ASSET_BASE (env) to your repo's raw base URL, e.g.:
#   https://raw.githubusercontent.com/<user>/kupa-deck-assets/main
#
# Claude, when building a deck:
#   1) List /mnt/user-data/uploads and set the CUSTOMER *_IMG paths below
#      to the real uploaded filenames (missing -> labeled placeholder).
#   2) web_fetch the customer URL + web_search to gather/VERIFY name,
#      strategic goals, leadership, and stats.
#   3) Rewrite each page's HTML content for the customer. Keep the CSS,
#      page architecture, terminology, and coil-binding gutter.
#   4) Build, render pages with pdf2image, review, then deliver.
# See BRAND_GUIDE.md for colors, terminology rules, and verified facts.
# =====================================================================
import base64, os, urllib.request
from playwright.sync_api import sync_playwright

ASSET_BASE = os.environ.get(
    "KUPA_ASSET_BASE",
    "https://raw.githubusercontent.com/YOUR-GH-USERNAME/kupa-deck-assets/main")

A = "/home/claude/assets"; F = "/home/claude/fonts"
os.makedirs(A, exist_ok=True); os.makedirs(F, exist_ok=True)

def _grab(urls, dest):
    if isinstance(urls, str): urls = [urls]
    last = None
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "kupa-deck"})
            with urllib.request.urlopen(req) as r, open(dest, "wb") as fh:
                fh.write(r.read())
            return
        except Exception as e:
            last = e
    raise RuntimeError(f"Download failed for {dest}: {last}")

# Font: from your repo, with public Montserrat as a fallback.
_grab([f"{ASSET_BASE}/Montserrat.ttf",
       "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"],
      f"{F}/Montserrat.ttf")
# BN brand images: from your repo.
for _n in ["bn_map.jpg", "founder.jpg", "reworld.jpg", "charities.jpg"]:
    _grab(f"{ASSET_BASE}/{_n}", f"{A}/{_n}")

def b64(p):
    with open(p, "rb") as f: return base64.b64encode(f.read()).decode()

# ---- CUSTOMER photos: from the chat uploads -> /mnt/user-data/uploads ----
# Claude: set each path to the actual uploaded filename for this deck.
UP = "/mnt/user-data/uploads"
HERO_IMG    = f"{UP}/hero_mockup.jpg"    # cover: KUPA station in customer branding
COUNTER_IMG = f"{UP}/counter.jpg"        # their current bottle filler / fixture
OLD_IMG     = f"{UP}/old_fountain.jpg"   # their current fountain
BOARD_IMG   = f"{UP}/board.jpg"          # current static board
WAYF_IMG    = f"{UP}/wayfinding.jpg"     # a high-traffic area at the site

def _placeholder(label):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (1200, 800), (241, 245, 246))
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, 1191, 791], outline=(115, 154, 164), width=3)
    d.text((40, 40), "[ " + label + " - upload image ]", fill=(93, 115, 120))
    p = "/home/claude/_ph_" + label + ".jpg"; img.save(p, quality=70); return p

def b64img(path, label):
    return b64(path if os.path.exists(path) else _placeholder(label))

font_b64  = b64(f"{F}/Montserrat.ttf")
bnmap     = b64(f"{A}/bn_map.jpg")
founder   = b64(f"{A}/founder.jpg")
reworld   = b64(f"{A}/reworld.jpg")
charities = b64(f"{A}/charities.jpg")
hero      = b64img(HERO_IMG, "hero")
counter   = b64img(COUNTER_IMG, "counter")
old       = b64img(OLD_IMG, "fountain")
board     = b64img(BOARD_IMG, "board")
wayf      = b64img(WAYF_IMG, "wayfinding")

HTML = f"""<!doctype html><html><head><meta charset="utf-8">
<style>
@font-face {{
  font-family:'Montserrat';
  src:url(data:font/ttf;base64,{font_b64}) format('truetype');
  font-weight:100 900; font-style:normal;
}}
:root{{
  --ocean:#28565D; --rain:#99BFCD; --earth:#739AA4; --water:#B9E2EE; --fog:#F1F5F6;
  --ink:#16292c; --muted:#5d7378; --line:#d5e2e6;
}}
*{{margin:0;padding:0;box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact;}}
@page {{ size:Letter; margin:0; }}
html,body{{font-family:'Montserrat',sans-serif;color:var(--ink);}}
.page{{
  width:8.5in;height:11in;position:relative;overflow:hidden;
  background:linear-gradient(165deg,#ffffff 0%,#ffffff 58%,var(--fog) 100%);page-break-after:always;
}}
.page:last-child{{page-break-after:auto;}}
.pad{{padding:0.7in 0.72in;height:100%;display:flex;flex-direction:column;}}
.page:not(.cover) .pad{{justify-content:flex-start;}}
.page.fill .pad{{justify-content:space-between;}}
.page.econ .pad{{justify-content:flex-start;}}
.page.econ .ptable th,.page.econ .ptable td{{padding:5.5px 11px;}}
.page.econ .head{{margin-bottom:12px;}}

/* shared bits */
.kicker{{font-size:9.5px;letter-spacing:.28em;text-transform:uppercase;color:var(--earth);font-weight:700;}}
.brandbar{{display:flex;align-items:center;justify-content:space-between;}}
.wordmark{{font-size:11px;letter-spacing:.34em;font-weight:800;color:var(--ocean);text-transform:uppercase;}}
.tag{{font-size:8.5px;letter-spacing:.22em;color:var(--earth);text-transform:uppercase;font-weight:600;}}
.rule{{height:3px;background:var(--ocean);border:0;}}
h1{{font-weight:800;color:var(--ocean);line-height:1.02;letter-spacing:-.012em;}}
h2{{font-weight:800;color:var(--ocean);letter-spacing:-.01em;line-height:1.05;}}
h3{{font-weight:700;color:var(--ocean);}}
p{{font-weight:400;line-height:1.5;color:var(--ink);}}
.muted{{color:var(--muted);}}
.foot{{position:absolute;bottom:0.42in;left:0.72in;right:0.72in;display:flex;justify-content:space-between;
  font-size:8px;letter-spacing:.18em;text-transform:uppercase;color:var(--earth);font-weight:600;}}
.foot .ln{{height:1px;background:var(--line);position:absolute;top:-9px;left:0;right:0;}}

/* Coil-binding gutter: double-sided. Recto (odd) binds on the left; verso (even) binds on the right. */
.page:nth-child(odd) .pad{{padding-left:1.12in;}}
.page:nth-child(even) .pad{{padding-right:1.12in;}}
.page:nth-child(odd) .foot{{left:1.12in;right:0.72in;}}
.page:nth-child(even) .foot{{left:0.72in;right:1.12in;}}

/* COVER */
.cover{{background:linear-gradient(160deg,#fff 0%,#fff 46%,var(--fog) 100%);}}
.cover .top{{display:flex;flex-direction:column;gap:5px;}}
.cover h1{{font-size:50px;margin-top:30px;}}
.cover .sub{{font-size:15px;font-weight:500;color:var(--earth);margin-top:14px;max-width:6.4in;line-height:1.4;}}
.hero{{margin-top:26px;border-radius:10px;overflow:hidden;box-shadow:0 18px 40px -18px rgba(40,86,93,.55);
  border:1px solid var(--line);position:relative;}}
.hero img{{width:100%;display:block;}}
.heroTag{{position:absolute;left:0;bottom:0;background:rgba(40,86,93,.92);color:#fff;
  font-size:9px;letter-spacing:.18em;text-transform:uppercase;font-weight:600;padding:7px 14px;border-top-right-radius:8px;}}
.preparedRow{{margin-top:auto;display:flex;gap:36px;padding-top:22px;border-top:2px solid var(--ocean);}}
.preparedRow .lab{{font-size:8.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--earth);font-weight:700;}}
.preparedRow .val{{font-size:13px;font-weight:700;color:var(--ocean);margin-top:3px;}}
.preparedRow .val.sm{{font-size:11px;font-weight:500;color:var(--ink);}}

/* content header */
.head{{display:flex;flex-direction:column;gap:7px;margin-bottom:22px;}}
.head h2{{font-size:27px;margin-top:2px;}}
.lead{{font-size:12.5px;line-height:1.55;color:var(--ink);}}

/* pillar cards */
.pillars{{display:flex;flex-direction:column;gap:15px;margin-top:10px;flex:1;padding-bottom:6px;}}
.pillar{{display:flex;gap:14px;border:1px solid var(--line);border-radius:9px;padding:18px 18px;background:#fff;flex:1;align-items:center;}}
.pillar.lead-card{{background:var(--ocean);border-color:var(--ocean);}}
.pillar.lead-card .pt,.pillar.lead-card .pb{{color:#fff;}}
.pillar.lead-card .pnum{{color:var(--water);border-color:rgba(255,255,255,.4);}}
.pnum{{flex:0 0 auto;width:40px;height:40px;border:2px solid var(--rain);border-radius:50%;
  display:flex;align-items:center;justify-content:center;font-weight:800;color:var(--ocean);font-size:16px;}}
.pbody{{flex:1;}}
.pt{{font-size:16.5px;font-weight:800;color:var(--ocean);}}
.pgoal{{font-size:9px;letter-spacing:.16em;text-transform:uppercase;font-weight:700;color:var(--earth);margin-top:2px;}}
.pillar.lead-card .pgoal{{color:var(--water);}}
.pb{{font-size:13px;line-height:1.55;color:var(--ink);margin-top:8px;}}
.goalref{{display:flex;gap:9px;margin:2px 0 4px;}}
.gr{{flex:1;border:1px solid var(--line);border-radius:8px;padding:11px 12px;background:#fff;display:flex;flex-direction:column;gap:8px;position:relative;}}
.gr .grn{{width:23px;height:23px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:800;background:var(--fog);color:var(--earth);}}
.gr .grt{{font-size:10px;font-weight:700;color:var(--ink);line-height:1.3;}}
.gr.on{{border-color:var(--ocean);box-shadow:inset 0 2px 0 var(--ocean);}}
.gr.on .grn{{background:var(--ocean);color:#fff;}}
.gr.on .grt{{color:var(--ocean);}}
.gr.off{{opacity:.55;}}
.grtag{{align-self:flex-start;background:var(--ocean);color:#fff;font-size:7px;font-weight:800;letter-spacing:.1em;padding:3px 8px;border-radius:10px;text-transform:uppercase;}}
.grtag:before{{content:"";display:inline-block;width:3.5px;height:7px;border:solid #fff;border-width:0 1.5px 1.5px 0;transform:rotate(45deg);margin-right:5px;vertical-align:1px;}}
.goalnote{{font-size:9px;color:var(--muted);margin:8px 0 2px;letter-spacing:.02em;}}

/* two-up images */
.twoup{{display:flex;gap:14px;margin:8px 0 16px;}}
.shot{{flex:1;border-radius:9px;overflow:hidden;border:1px solid var(--line);position:relative;background:var(--fog);}}
.shot img{{width:100%;height:2.85in;object-fit:cover;display:block;}}
.shot .cap{{position:absolute;top:0;left:0;background:rgba(40,86,93,.92);color:#fff;font-size:8px;
  letter-spacing:.16em;text-transform:uppercase;font-weight:700;padding:5px 10px;border-bottom-right-radius:8px;}}
.shotnote{{font-size:9.5px;color:var(--muted);padding:8px 10px 10px;line-height:1.4;}}

/* stat strip */
.statstrip{{display:flex;gap:0;border:1px solid var(--line);border-radius:9px;overflow:hidden;margin:2px 0 14px;}}
.stat{{flex:1;padding:13px 12px;border-right:1px solid var(--line);}}
.stat:last-child{{border-right:0;}}
.stat .n{{font-size:16px;font-weight:800;color:var(--ocean);letter-spacing:-.01em;white-space:nowrap;}}
.stat .l{{font-size:8.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--earth);font-weight:600;margin-top:3px;line-height:1.3;}}

/* body blocks */
.block{{margin-top:18px;}}
.block h3{{font-size:12.5px;margin-bottom:5px;}}
.block p{{font-size:11px;line-height:1.5;}}
.callout{{background:var(--fog);border-left:4px solid var(--ocean);border-radius:0 8px 8px 0;
  padding:16px 18px;margin-top:18px;}}
.callout p{{font-size:11px;line-height:1.5;}}
.callout b{{color:var(--ocean);}}
.callout.pin{{margin-top:auto;}}

/* econ table */
.ptable{{width:100%;border-collapse:collapse;margin-top:4px;font-size:10.5px;}}
.ptable th{{background:var(--ocean);color:#fff;text-align:left;padding:8px 11px;font-weight:700;
  font-size:9px;letter-spacing:.08em;text-transform:uppercase;}}
.ptable td{{padding:8px 11px;border-bottom:1px solid var(--line);}}
.ptable tr:nth-child(even) td{{background:var(--fog);}}
.ptable td.r,.ptable th.r{{text-align:right;}}
.ptable .net{{color:var(--ocean);font-weight:800;}}
.beven{{background:var(--water);}}
.bhi td{{background:var(--ocean)!important;color:#fff;}}
.bhi td.net{{color:#fff;}}
.freebadge{{display:inline-block;background:var(--water);color:var(--ocean);font-weight:800;
  font-size:9px;letter-spacing:.1em;text-transform:uppercase;padding:5px 11px;border-radius:20px;margin-bottom:8px;}}

/* steps */
.steps{{display:flex;flex-direction:column;gap:13px;margin-top:10px;}}
.step{{display:flex;gap:13px;align-items:flex-start;}}
.sdot{{flex:0 0 auto;width:26px;height:26px;border-radius:50%;background:var(--ocean);color:#fff;
  font-weight:800;font-size:12px;display:flex;align-items:center;justify-content:center;}}
.step .st{{font-size:11.5px;font-weight:700;color:var(--ocean);}}
.step .sd{{font-size:10px;color:var(--ink);line-height:1.4;margin-top:2px;}}
.contact{{margin-top:0;background:var(--ocean);border-radius:10px;padding:18px 22px;color:#fff;display:flex;
  justify-content:space-between;align-items:center;}}
.contact .ct{{font-size:14px;font-weight:800;}}
.contact .cs{{font-size:10px;color:var(--water);margin-top:4px;letter-spacing:.04em;}}
.contact .cb{{font-size:9px;letter-spacing:.2em;text-transform:uppercase;font-weight:700;color:var(--water);
  border:1.5px solid var(--rain);border-radius:6px;padding:9px 14px;}}
.small{{font-size:8.5px;color:var(--muted);line-height:1.4;margin-top:9px;}}

/* value chain strip */
.chain{{display:flex;align-items:stretch;gap:7px;margin:2px 0 4px;}}
.cstep{{flex:1;background:var(--fog);border:1px solid var(--line);border-radius:8px;padding:11px 9px;text-align:center;position:relative;}}
.cstep .cn{{font-size:8px;font-weight:800;color:var(--rain);letter-spacing:.1em;}}
.cstep .ctt{{font-size:9.5px;font-weight:800;color:var(--ocean);line-height:1.18;margin-top:4px;text-transform:uppercase;letter-spacing:.02em;}}
.cstep .csub{{font-size:7.5px;color:var(--muted);margin-top:3px;line-height:1.25;}}
.cstep .arr{{position:absolute;right:-6px;top:50%;transform:translateY(-50%);color:var(--rain);font-weight:800;font-size:12px;z-index:2;}}

/* big stat grid */
.statgrid{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:8px 0;}}
.sg{{border:1px solid var(--line);border-radius:9px;padding:17px 18px;background:#fff;display:flex;align-items:baseline;gap:12px;}}
.sg .n{{font-size:26px;font-weight:800;color:var(--ocean);letter-spacing:-.02em;line-height:1;}}
.sg .l{{font-size:9.5px;color:var(--muted);font-weight:600;line-height:1.3;}}

/* founder row */
.founder{{display:flex;gap:16px;align-items:center;background:var(--ocean);border-radius:10px;padding:14px;margin-top:4px;}}
.founder img{{width:2.0in;border-radius:7px;display:block;flex:0 0 auto;}}
.founder .fq{{color:#fff;}}
.founder .fq p{{color:#fff;font-size:11px;line-height:1.5;font-style:italic;}}
.founder .fn{{color:var(--water);font-size:10px;font-weight:700;letter-spacing:.04em;margin-top:8px;text-transform:uppercase;}}

/* flavor chips */
.chips{{display:flex;flex-wrap:wrap;gap:7px;margin:4px 0 2px;}}
.chip{{font-size:9.5px;font-weight:600;color:var(--ocean);background:var(--fog);border:1px solid var(--line);
  border-radius:20px;padding:5px 12px;}}
.chip.en{{background:var(--ocean);color:#fff;border-color:var(--ocean);}}
.chip.diet{{background:#fff;border-color:var(--earth);color:var(--earth);}}

/* zeros grid */
.zeros{{display:grid;grid-template-columns:repeat(4,1fr);gap:9px;margin:4px 0;}}
.z{{border:1px solid var(--line);border-radius:9px;padding:11px 6px;text-align:center;background:#fff;}}
.z .zn{{font-size:22px;font-weight:800;color:var(--ocean);line-height:1;}}
.z .zl{{font-size:8px;letter-spacing:.08em;text-transform:uppercase;color:var(--earth);font-weight:600;margin-top:5px;line-height:1.25;}}

/* comparison table */
.cmp{{width:100%;border-collapse:collapse;margin-top:4px;font-size:10.5px;}}
.cmp th{{padding:12px 12px;font-size:9px;letter-spacing:.07em;text-transform:uppercase;font-weight:800;}}
.cmp th.cat{{background:#fff;}}
.cmp th.bad{{background:var(--earth);color:#fff;}}
.cmp th.good{{background:var(--ocean);color:#fff;}}
.cmp td{{padding:14px 12px;border-bottom:1px solid var(--line);vertical-align:middle;}}
.cmp td.cat{{font-weight:800;color:var(--ocean);background:var(--fog);width:23%;}}
.cmp td.bigbad{{font-weight:800;color:var(--earth);font-size:15px;}}
.cmp td.biggood{{font-weight:800;color:var(--ocean);font-size:15px;}}
.cmp .u{{display:block;font-size:8.5px;color:var(--muted);font-weight:400;margin-top:2px;line-height:1.3;}}

/* logo row */
.logos{{display:flex;align-items:center;justify-content:center;gap:26px;background:#fff;border:1px solid var(--line);
  border-radius:9px;padding:6px 14px;margin-top:6px;}}
.logos img{{height:0.95in;display:block;}}

/* numbered marketing items */
.mlist{{display:flex;flex-direction:column;gap:14px;margin-top:8px;}}
.mitem{{display:flex;gap:12px;align-items:flex-start;}}
.mitem .mn{{flex:0 0 auto;width:24px;height:24px;background:var(--ocean);color:#fff;font-weight:800;font-size:11px;
  display:flex;align-items:center;justify-content:center;border-radius:5px;}}
.mitem .mt{{font-size:11px;font-weight:800;color:var(--ocean);}}
.mitem .md{{font-size:10px;color:var(--ink);line-height:1.4;margin-top:2px;}}
.pgrid{{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:8px;}}
.pcard{{border:1px solid var(--line);border-radius:9px;padding:20px 22px;background:#fff;display:flex;flex-direction:column;justify-content:center;}}
.pcard .pn2{{width:34px;height:34px;background:var(--ocean);color:#fff;font-weight:800;font-size:16px;
  display:flex;align-items:center;justify-content:center;border-radius:6px;margin-bottom:13px;}}
.pcard .pt2{{font-size:18px;font-weight:800;color:var(--ocean);}}
.pcard .pd2{{font-size:14px;color:var(--ink);line-height:1.5;margin-top:8px;}}
.imgcap{{border-radius:9px;overflow:hidden;border:1px solid var(--line);position:relative;background:#fff;margin-top:4px;}}
.imgcap img{{width:100%;display:block;}}
.imgcap .cap{{position:absolute;top:0;left:0;background:rgba(40,86,93,.92);color:#fff;font-size:8px;
  letter-spacing:.16em;text-transform:uppercase;font-weight:700;padding:5px 10px;border-bottom-right-radius:8px;}}
.offer{{display:flex;gap:14px;margin-top:8px;align-items:stretch;flex:1;}}
.ocard{{flex:1;border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff;display:flex;flex-direction:column;}}
.ocard-h{{background:var(--ocean);color:#fff;font-weight:800;font-size:13px;padding:13px 18px;letter-spacing:.01em;}}
.ocard-h.ask{{background:var(--earth);}}
.olist{{list-style:none;padding:18px 18px;margin:0;display:flex;flex-direction:column;justify-content:space-between;flex:1;}}
.olist li{{position:relative;padding-left:22px;font-size:14.5px;line-height:1.5;color:var(--ink);align-self:start;}}
.olist li:before{{content:"";position:absolute;left:0;top:8px;width:9px;height:9px;border-radius:50%;background:var(--rain);}}
.olist li b{{color:var(--ocean);}}
.outcome{{display:flex;border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-top:14px;}}
.outcome .oc{{flex:1;padding:15px 18px;}}
.outcome .oc.win{{background:var(--ocean);}}
.outcome .oc.win .oc-t{{color:var(--water);}}
.outcome .oc.win .oc-d{{color:#fff;}}
.outcome .oc.out{{background:var(--fog);}}
.outcome .oc-t{{font-size:10px;font-weight:800;color:var(--ocean);text-transform:uppercase;letter-spacing:.08em;}}
.outcome .oc-d{{font-size:10.5px;line-height:1.45;color:var(--ink);margin-top:6px;}}
</style></head><body>

<!-- ===== COVER ===== -->
<div class="page cover"><div class="pad">
  <div class="brandbar">
    <span class="wordmark">Bottleless&nbsp;Nation</span>
    <span class="tag">Executive Guide&nbsp;&nbsp;·&nbsp;&nbsp;Confidential</span>
  </div>
  <hr class="rule" style="margin-top:9px;">
  <div class="top">
    <span class="kicker" style="margin-top:34px;">Powered by KUPA</span>
    <h1>The KUPA<br>Hydration Station</h1>
    <p class="sub">A mission-aligned hydration feature for the YMCA of Greater Indianapolis &mdash;
    one that advances healthy living, modernizes member communication, and funds itself.</p>
  </div>
  <div class="hero">
    <img src="data:image/jpeg;base64,{hero}">
    <span class="heroTag">Concept rendering &mdash; KUPA Station in Y branding</span>
  </div>
  <div class="preparedRow">
    <div><div class="lab">Prepared for</div><div class="val">Gregg Hiland</div><div class="val sm">President &amp; CEO, YMCA of Greater Indianapolis</div></div>
    <div><div class="lab">Prepared by</div><div class="val">Bottleless Nation</div><div class="val sm">KUPA Hydration Program</div></div>
    <div><div class="lab">Meeting</div><div class="val">June 2026</div><div class="val sm">One&#8209;hour executive review</div></div>
  </div>
</div></div>

<!-- ===== PAGE 2 — MISSION ===== -->
<div class="page"><div class="pad">
  <div class="head">
    <span class="kicker">Why it fits the Y</span>
    <h2>Hydration, mapped to your strategic plan</h2>
    <p class="lead">The Y&rsquo;s strategic plan names four goals. A KUPA Station directly advances three of them &mdash;
    not as a vendor add&#8209;on, but as infrastructure that reinforces the work you&rsquo;re already doing.</p>
  </div>
  <div class="goalref">
    <div class="gr on"><span class="grn">1</span><span class="grt">Positively impact health outcomes</span><span class="grtag">KUPA</span></div>
    <div class="gr off"><span class="grn">2</span><span class="grt">Increase access to education &amp; career opportunities</span></div>
    <div class="gr on"><span class="grn">3</span><span class="grt">Support families &amp; position youth for success</span><span class="grtag">KUPA</span></div>
    <div class="gr on"><span class="grn">4</span><span class="grt">Expand charitable support</span><span class="grtag">KUPA</span></div>
  </div>
  <div class="goalnote">All four strategic goals are shown for reference. A KUPA Station directly advances the three highlighted &mdash; goals 1, 3, and 4. Here&rsquo;s how:</div>
  <div class="pillars">
    <div class="pillar lead-card">
      <div class="pnum">1</div>
      <div class="pbody">
        <div class="pt">Positively impact health outcomes</div>
        <div class="pgoal">Strategic goal &middot; healthy living</div>
        <div class="pb">Your plan notes an estimated 12% of Indiana residents have diabetes and 34% of Hoosiers
        are pre&#8209;diabetic or at risk. KUPA pours reverse osmosis, pH&#8209;balanced water plus flavored, electrolyte, and
        sparkling options &mdash; a zero&#8209;sugar alternative to the soda and sports drinks members reach
        for otherwise. It reinforces the behavior change your Diabetes Prevention Program is built to create.</div>
      </div>
    </div>
    <div class="pillar">
      <div class="pnum">3</div>
      <div class="pbody">
        <div class="pt">Support families &amp; position youth for success</div>
        <div class="pgoal">Strategic goal &middot; youth development</div>
        <div class="pb">Camps, preschool, swim, and youth sports run on hydration. Flavored pours make water the
        appealing choice over sugary drinks, and a refillable station builds healthy, sustainable habits early.</div>
      </div>
    </div>
    <div class="pillar">
      <div class="pnum">4</div>
      <div class="pbody">
        <div class="pt">Expand charitable support</div>
        <div class="pgoal">Strategic goal &middot; social responsibility</div>
        <div class="pb">The optional Vend Blend model turns the station into a recurring, unrestricted revenue stream,
        and its digital display adds another: a year&#8209;round canvas for annual giving and donor recognition that also
        carries a sponsor advertising revenue&#8209;share. New dollars that don&rsquo;t compete with the annual campaign (pages 6&ndash;7).</div>
      </div>
    </div>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>02</span></div>
</div></div>

<!-- ===== PAGE 3 — THE PARTNER ===== -->
<div class="page"><div class="pad">
  <div class="head">
    <span class="kicker">The partner</span>
    <h2>Who you&rsquo;re partnering with</h2>
    <p class="lead">Bottleless Nation is the only true end&#8209;to&#8209;end provider in bottleless water and ice &mdash;
    designing and manufacturing its own systems, assembling them in the USA, then running the entire program:
    hydration and sustainability planning, world&#8209;class service with IoT reporting, simple billing, and measurable impact.</p>
  </div>
  <div class="imgcap" style="margin-bottom:14px;">
    <span class="cap">Nationwide footprint &middot; manufacturing in Indiana</span>
    <img src="data:image/jpeg;base64,{bnmap}">
  </div>
  <div class="chain">
    <div class="cstep"><div class="cn">01</div><div class="ctt">Product Manufacturing</div><div class="csub">Assembled in the USA</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">02</div><div class="ctt">Hydration &amp; Sustainability Planning</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">03</div><div class="ctt">Service &amp; IoT Reporting</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">04</div><div class="ctt">Billing &amp; Collections</div><div class="csub">Pure Water Partners</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">05</div><div class="ctt">Our Impact</div></div>
  </div>
  <div class="statgrid" style="margin-top:13px;">
    <div class="sg"><span class="n">97.5%</span><span class="l">Customer retention</span></div>
    <div class="sg"><span class="n">40,000+</span><span class="l">Units in the field</span></div>
    <div class="sg"><span class="n">656M</span><span class="l">Plastic bottles saved per year</span></div>
    <div class="sg"><span class="n">875,000</span><span class="l">People hydrated daily</span></div>
  </div>
  <div class="callout" style="margin-top:13px;">
    <p><b>Experts for your industry.</b> BN partners with universities, professional sports franchises, healthcare
    networks, hospitality groups, and government agencies &mdash; large, member&#8209;serving institutions that look a lot like the Y.</p>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>03</span></div>
</div></div>

<!-- ===== PAGE 4 — TODAY vs KUPA / SUSTAINABILITY ===== -->
<div class="page fill"><div class="pad">
  <div class="head">
    <span class="kicker">Today vs. KUPA</span>
    <h2>From a fountain to a hydration destination</h2>
    <p class="lead">Members already choose filtered water over bottles &mdash; but the Elkay filler doing the work is
    simple filtration. KUPA turns that same tap into reverse&#8209;osmosis&#8209;purified, pH&#8209;balanced water,
    keeps it free, and finally gives the Y the credit, data, and upside.</p>
  </div>
  <div class="twoup">
    <div class="shot">
      <span class="cap">Today &middot; standard fountain</span>
      <img src="data:image/jpeg;base64,{old}">
      <div class="shotnote">A capable fixture &mdash; but no flavor, no electrolytes, no member touchpoint, and no story to tell.</div>
    </div>
    <div class="shot">
      <span class="cap">Today &middot; simple-filtration filler</span>
      <img src="data:image/jpeg;base64,{counter}">
      <div class="shotnote">The Elkay filler has logged 642,711 fills &mdash; demand for better hydration is proven. But it&rsquo;s de&#8209;chlorinated tap water, not purified.</div>
    </div>
  </div>
  <div style="display:flex;gap:14px;align-items:stretch;">
    <div class="ocard">
      <div class="ocard-h ask">Today &middot; simple filtration</div>
      <div style="padding:13px 16px;font-size:11px;line-height:1.5;color:var(--ink);">The Elkay filler uses carbon filtration &mdash; it removes chlorine, pesticides, and solvents, but <b style="color:var(--ocean);">can&rsquo;t remove dissolved solids</b> such as lead, arsenic, and microplastics. The result is chilled, de&#8209;chlorinated tap water.</div>
    </div>
    <div class="ocard">
      <div class="ocard-h">KUPA &middot; reverse osmosis purification</div>
      <div style="padding:13px 16px;font-size:11px;line-height:1.5;color:var(--ink);">Reverse osmosis removes solids, arsenic, pharmaceuticals, microplastics, and metals for <b style="color:var(--ocean);">99% pure water</b>, then re&#8209;mineralizes and pH&#8209;balances it for healthy, alkaline&#8209;leaning hydration.</div>
    </div>
  </div>
  <div class="block">
    <h3>What KUPA also adds</h3>
    <p>Beyond purity, KUPA layers on flavored, electrolyte, and sparkling options &mdash; plain still water always free.
    It&rsquo;s fully bottleless, and every pour is metered, so the Y finally has usage data and a sustainability story it can publish.</p>
  </div>
  <div class="callout">
    <p><b>Equity stays intact.</b> No member is ever priced out of water. Plain still and sparkling are free at every
    size; members only pay if they choose to add a flavor or electrolyte &mdash; consistent with the Y&rsquo;s commitment to access for all.</p>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>04</span></div>
</div></div>

<!-- ===== PAGE 5 — THE WATER ===== -->
<div class="page fill"><div class="pad">
  <div class="head">
    <span class="kicker">The product</span>
    <h2>Cleaner water, zero metabolic burden</h2>
    <p class="lead">Every KUPA Station purifies tap water through a five&#8209;stage reverse&#8209;osmosis process,
    then finishes it with naturally derived flavors and 100% natural&#8209;mineral electrolytes &mdash; 99.2% R/O
    pH&#8209;balanced water, with no sugar, no calories, and no caffeine.</p>
  </div>
  <div class="grp">
  <h3 style="font-size:11px;margin:2px 0 6px;color:var(--earth);letter-spacing:.04em;">Five-stage purification</h3>
  <div class="chain">
    <div class="cstep"><div class="cn">01</div><div class="ctt">Sediment Filter</div><div class="csub">Dirt, silt, rust, pipe residue</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">02</div><div class="ctt">Pre-Carbon Filter</div><div class="csub">Chlorine, chemicals, pesticides</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">03&middot;04</div><div class="ctt">Dual Reverse Osmosis</div><div class="csub">Solids, arsenic, pharmaceuticals, metals</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">05</div><div class="ctt">Final Polishing</div><div class="csub">Coconut-shell carbon for taste</div></div>
  </div>
  </div>
  <div class="grp">
  <h3 style="font-size:11px;margin:0 0 6px;color:var(--earth);letter-spacing:.04em;">What&rsquo;s not in it</h3>
  <div class="zeros">
    <div class="z"><div class="zn">0</div><div class="zl">Calories</div></div>
    <div class="z"><div class="zn">0g</div><div class="zl">Sugar</div></div>
    <div class="z"><div class="zn">0g</div><div class="zl">Caffeine</div></div>
    <div class="z"><div class="zn">0g</div><div class="zl">Sodium</div></div>
    <div class="z"><div class="zn">0</div><div class="zl">Microplastics</div></div>
    <div class="z"><div class="zn">0</div><div class="zl">Lead</div></div>
    <div class="z"><div class="zn">0</div><div class="zl">Chlorine</div></div>
    <div class="z"><div class="zn">0</div><div class="zl">Pharmaceuticals</div></div>
  </div>
  <div class="small" style="margin-top:7px;">Nutrition per 8&nbsp;oz serving. Microplastics, lead, chlorine, and pharmaceuticals reduced through the five&#8209;stage purification process.</div>
  </div>
  <div class="grp">
  <h3 style="font-size:11px;margin:0 0 6px;color:var(--earth);letter-spacing:.04em;">What&rsquo;s in it &mdash; ingredients in 10&nbsp;oz</h3>
  <div class="statgrid" style="grid-template-columns:repeat(3,1fr);margin:0;">
    <div class="sg"><span class="n">99.2%</span><span class="l">R/O pH Balanced Water</span></div>
    <div class="sg"><span class="n">0.4%</span><span class="l">Naturally derived fruit extract</span></div>
    <div class="sg"><span class="n">0.4%</span><span class="l">Mineral-based electrolytes</span></div>
  </div>
  </div>
  <div class="grp">
  <h3 style="font-size:11px;margin:0 0 6px;color:var(--earth);letter-spacing:.04em;">16 flavors, two enhancements &mdash; naturally derived from real fruit</h3>
  <div class="chips">
    <span class="chip">Black Cherry</span><span class="chip">Grapefruit</span><span class="chip">Lemon</span><span class="chip">Lime</span>
    <span class="chip">Mandarin</span><span class="chip">Mango</span><span class="chip">Mint</span><span class="chip">Passion Fruit</span>
    <span class="chip">Raspberry</span><span class="chip">Strawberry</span><span class="chip">Watermelon</span><span class="chip">Lemon Mint</span>
    <span class="chip">Lemon Raspberry</span><span class="chip">Melon Raspberry</span><span class="chip">Strawberry Hibiscus</span><span class="chip">Pineapple Coconut</span>
    <span class="chip en">+ Electrolytes</span><span class="chip en">+ Flavor-Up</span>
  </div>
  <div style="display:flex;gap:9px;align-items:center;margin-top:14px;flex-wrap:wrap;">
    <span style="font-size:9px;letter-spacing:.16em;text-transform:uppercase;font-weight:700;color:var(--earth);">Dietary</span>
    <span class="chip diet">No allergens</span><span class="chip diet">Naturally gluten-free</span><span class="chip diet">No animal products</span>
  </div>
  </div>
  <div class="callout">
    <p><b>Why it matters for the Y:</b> zero sugar and zero caffeine make KUPA ideal for everyday hydration &mdash;
    clean minerals and electrolytes without the blood&#8209;sugar spikes, crashes, and empty calories of sugary sports
    drinks. It supports the diabetes&#8209;prevention mission rather than working against it.</p>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>05</span></div>
</div></div>

<!-- ===== PAGE 6 — THE SCREEN / GIVING ===== -->
<div class="page"><div class="pad">
  <div class="head">
    <span class="kicker">The display</span>
    <h2>The screen that promotes the mission &mdash; and earns revenue</h2>
    <p class="lead">Every KUPA Station carries a large digital display at eye level in your busiest corridors, and it
    earns its place two ways: promoting the Y&rsquo;s mission and generating advertising revenue. It does what a printed
    board can&rsquo;t, right where members already pause.</p>
  </div>
  <div class="twoup">
    <div class="shot">
      <span class="cap">Today &middot; static board</span>
      <img src="data:image/jpeg;base64,{board}">
      <div class="shotnote">Signature events, annual giving tiers, and Y history &mdash; printed, fixed, and easy to walk past.</div>
    </div>
    <div class="shot">
      <span class="cap">KUPA &middot; living display</span>
      <img src="data:image/jpeg;base64,{hero}">
      <div class="shotnote">Rotating and current &mdash; giving appeals, event promotion, donor recognition, program highlights, and sponsor advertising.</div>
    </div>
  </div>
  <div class="block">
    <h3>Promotes the mission, all year</h3>
    <p>The display turns a water stop into the most&#8209;seen screen in the branch. Rotate annual&#8209;giving appeals,
    recognize donors by name, promote signature events and fundraisers, and surface
    Diabetes Prevention and youth programming &mdash; all updated centrally across locations, not reprinted one board at a time.</p>
  </div>
  <div class="block">
    <h3>Advertising revenue, built in</h3>
    <p>The same screen is also a revenue source. Local sponsors underwrite rotating ad time, generating
    <b>passive, unrestricted advertising income</b> &mdash; dollars that map straight to the Y&rsquo;s &ldquo;Expand
    Charitable Support&rdquo; goal without adding a single ask to the annual campaign. You approve every advertiser and
    control exactly what runs. And because a fill averages <b>16&nbsp;seconds</b>, every pour is roughly 16 seconds of
    uninterrupted, eye&#8209;level signage and advertising &mdash; captive attention sponsors will pay for.</p>
  </div>
  <div class="callout">
    <p><b>Two returns from one screen:</b> a year&#8209;round mission megaphone <i>and</i> an advertising revenue
    stream &mdash; about <b>16 seconds</b> of uninterrupted attention per fill, in the highest&#8209;traffic spot in the building.</p>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>06</span></div>
</div></div>

<!-- ===== PAGE 5 — VEND BLEND ECONOMICS ===== -->
<div class="page econ"><div class="pad">
  <div class="head">
    <span class="kicker">Vend Blend &middot; the economics</span>
    <h2>A feature that funds itself</h2>
    <p class="lead">Vend Blend adds a card reader to the station; the lease and consumables are unchanged, so your cost
    structure stays the same. The difference is revenue &mdash; the machine meters and prices each pour automatically,
    members pay only for flavor and electrolyte enhancements, and still and sparkling water stay free at every size.
    Guest drinks generate income that offsets, and can exceed, your monthly program cost.</p>
  </div>
  <span class="freebadge">Still &amp; sparkling water &mdash; always free</span>
  <h3 style="font-size:11px;margin:4px 0 4px;color:var(--earth);letter-spacing:.04em;">Customer price list</h3>
  <table class="ptable">
    <tr><th>Size</th><th class="r">Single flavor</th><th class="r">Flavor + electrolytes</th><th class="r">+ Flavor-Up</th></tr>
    <tr><td>16.9&nbsp;oz (500&nbsp;ml)</td><td class="r">$0.50</td><td class="r">$1.40</td><td class="r">$1.90</td></tr>
    <tr><td>24&nbsp;oz (700&nbsp;ml)</td><td class="r">$0.70</td><td class="r">$1.96</td><td class="r">$2.66</td></tr>
  </table>
  <h3 style="font-size:11px;margin:13px 0 4px;color:var(--earth);letter-spacing:.04em;">What you keep per drink</h3>
  <table class="ptable">
    <tr><th>Example drink</th><th class="r">Price</th><th class="r">Your cost</th><th class="r">Processing*</th><th class="r">Net to you</th></tr>
    <tr><td>Single flavor &middot; 16.9&nbsp;oz</td><td class="r">$0.50</td><td class="r">$0.22</td><td class="r">$0.03</td><td class="r net">$0.25</td></tr>
    <tr><td>Flavor + electrolytes &middot; 16.9&nbsp;oz</td><td class="r">$1.40</td><td class="r">$0.53</td><td class="r">$0.08</td><td class="r net">$0.79</td></tr>
    <tr><td>Flavor + electrolytes &middot; 24&nbsp;oz</td><td class="r">$1.96</td><td class="r">$0.74</td><td class="r">$0.12</td><td class="r net">$1.11</td></tr>
  </table>
  <h3 style="font-size:11px;margin:13px 0 4px;color:var(--earth);letter-spacing:.04em;">The machine pays for itself&nbsp;&mdash;&nbsp;16.9&nbsp;oz flavor&nbsp;+&nbsp;electrolytes</h3>
  <table class="ptable">
    <tr><th>Paid drinks / day</th><th class="r">Monthly gross</th><th class="r">Margin after costs</th><th class="r">Annualized net</th></tr>
    <tr class="beven"><td>16 &nbsp;<span style="font-weight:700;color:var(--ocean);">break-even</span></td><td class="r">$380</td><td class="r">$0</td><td class="r net">$0</td></tr>
    <tr><td>40</td><td class="r">$949</td><td class="r">$572</td><td class="r net">$6,867</td></tr>
    <tr><td>75</td><td class="r">$1,779</td><td class="r">$1,402</td><td class="r net">$16,830</td></tr>
    <tr class="bhi"><td>150</td><td class="r">$3,558</td><td class="r">$3,182</td><td class="r net">$38,178</td></tr>
  </table>
  <div class="callout">
    <p><b>Executive takeaway.</b> Vend Blend converts the station from a feature expense into a self&#8209;funding &mdash;
    and potentially profitable &mdash; revenue stream, while keeping still and sparkling water free for everyone. A
    16.9&nbsp;oz flavored + electrolyte drink sells for $1.40, below a single canned sparkling water and with more volume
    and customization. The one&#8209;time start&#8209;up (initial flavor box and installation, roughly $2,100) is typically
    recovered within six months at modest traffic &mdash; about 31 paid drinks per day &mdash; after which the machine
    covers its lease and runs as upside. In higher&#8209;traffic settings it generates meaningful annual income, and the Y
    sets every price.</p>
  </div>
  <p class="small">*Processing reflects standard card&#8209;processing terms: 5.95% per transaction plus a $9.95 monthly device fee (included in the
  fixed monthly cost above). Net figures are per paid drink. Still and sparkling water generate no revenue and are excluded
  from paid&#8209;drink counts. Figures per Bottleless Nation Vend Blend model, May 2026.</p>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>07</span></div>
</div></div>

<!-- ===== PAGE 8 — SUSTAINABILITY LOCAL ===== -->
<div class="page"><div class="pad">
  <div class="head">
    <span class="kicker">Sustainability</span>
    <h2>Sustainability you can measure &mdash; powered locally</h2>
    <p class="lead">KUPA takes plastic out of the equation, and Bottleless Nation closes a loop few competitors even attempt.</p>
  </div>
  <div style="flex:1;display:flex;flex-direction:column;justify-content:center;">
  <table class="cmp" style="height:88%;">
    <tr><th class="cat"></th><th class="bad">Bottled</th><th class="good">Bottleless &middot; KUPA</th></tr>
    <tr><td class="cat">Plastic production</td><td class="bigbad">17 million<span class="u">barrels of oil used annually in the US to produce plastic bottles</span></td><td class="biggood">0<span class="u">plastic bottles produced</span></td></tr>
    <tr><td class="cat">Water quality</td><td class="bigbad">325 PPM<span class="u">of microplastics, on average, in drinking water</span></td><td class="biggood">99% pure<span class="u">drinking water from our purification process</span></td></tr>
    <tr><td class="cat">Emissions</td><td class="bigbad">1.5 lbs CO<sub>2</sub><span class="u">released producing &amp; transporting one 1&#8209;liter bottle</span></td><td class="biggood">0 lbs CO<sub>2</sub><span class="u">from plastic production</span></td></tr>
    <tr><td class="cat">Plastic pollution</td><td class="bigbad">91%<span class="u">of plastic water bottles end up in landfills or oceans</span></td><td class="biggood">0%<span class="u">plastic water bottle pollution</span></td></tr>
  </table>
  </div>
  <div class="callout">
    <p style="display:flex;align-items:center;gap:15px;"><img src="data:image/jpeg;base64,{reworld}" style="height:0.4in;display:block;flex:0 0 auto;">
    <span><b>Closing the loop, in Indianapolis.</b> Through BN&rsquo;s Reworld partnership, used filters are diverted from
    landfills to a waste&#8209;to&#8209;energy facility and converted into carbon&#8209;negative electricity and steam that
    helps power BN&rsquo;s headquarters city of Indianapolis. To our knowledge, BN is the only company in the market
    actively processing its own used filters.</span></p>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>08</span></div>
</div></div>

<!-- ===== PAGE 9 — GIVING & PARTNERSHIP ===== -->
<div class="page"><div class="pad">
  <div class="head">
    <span class="kicker">Impact &amp; partnership</span>
    <h2>Every system gives back</h2>
    <p class="lead">Each installed system funds the Bottleless Nation Charitable Foundation &mdash; and unlocks
    co&#8209;branded partnership value the Y can put to work.</p>
  </div>
  <div class="twoup">
    <div class="shot" style="display:flex;flex-direction:column;">
      <span class="cap">BN Charitable Foundation</span>
      <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:9px;padding:34px 18px 18px;">
        <div style="font-size:36px;font-weight:800;color:var(--ocean);line-height:1;">$255,600</div>
        <div style="font-size:10px;color:var(--muted);line-height:1.45;">donated in the Foundation&rsquo;s first two years to clean&#8209;water, environmental&#8209;cleanup, and plastic&#8209;reduction charities whose mission aligns with the Y&rsquo;s.</div>
      </div>
    </div>
    <div class="imgcap" style="flex:1;align-self:stretch;">
      <span class="cap">Foundation partners</span>
      <img src="data:image/jpeg;base64,{charities}">
    </div>
  </div>
  <div style="flex:1;display:flex;flex-direction:column;padding-top:14px;">
  <h3 style="font-size:12.5px;color:var(--ocean);margin:0 0 6px;">What the partnership includes</h3>
  <div class="pgrid">
    <div class="pcard"><div class="pn2">1</div><div class="pt2">Co-branding</div><div class="pd2">A partnership logo, photos, video, graphics, and copy for the Y to use in its own marketing and communications.</div></div>
    <div class="pcard"><div class="pn2">2</div><div class="pt2">Exposure &amp; cross-promotion</div><div class="pd2">Features on BN&rsquo;s website, the quarterly BNCF newsletter, a blog, an email to all current customers, and social channels.</div></div>
    <div class="pcard"><div class="pn2">3</div><div class="pt2">Transparency &amp; reporting</div><div class="pd2">Proof of how the Y&rsquo;s impact supports sustainability excellence and water&#8209;related charities.</div></div>
    <div class="pcard"><div class="pn2">4</div><div class="pt2">Branded reusable bottles</div><div class="pd2">Partner&#8209;branded reusable water bottles and additional merchandise for the Y&rsquo;s team.</div></div>
  </div>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>09</span></div>
</div></div>

<!-- ===== PAGE 10 — PLACEMENT + ROLLOUT ===== -->
<div class="page fill"><div class="pad">
  <div class="head">
    <span class="kicker">Placement &amp; rollout</span>
    <h2>Start where the traffic is. Scale across the association.</h2>
    <p class="lead">A yes here isn&rsquo;t one machine &mdash; it&rsquo;s a path across an association serving nearly
    150,000 people through roughly a dozen branches plus camp. We&rsquo;d prove it first, then standardize.</p>
  </div>
  <div class="twoup">
    <div class="shot">
      <span class="cap">High-traffic placement</span>
      <img src="data:image/jpeg;base64,{wayf}">
      <div class="shotnote">Member flow concentrates at gym entrances, pool access, group&#8209;exercise studios, and the lobby &mdash; the natural homes for a station.</div>
    </div>
    <div class="shot" style="display:flex;flex-direction:column;">
      <span class="cap">Suggested first sites</span>
      <div style="flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px;padding:34px 18px 18px;">
        <p style="font-size:10.5px;line-height:1.45;"><b style="color:var(--ocean);">Irsay Family YMCA at CityWay</b> &mdash; high visibility, downtown flagship.</p>
        <p style="font-size:10.5px;line-height:1.45;"><b style="color:var(--ocean);">Jordan YMCA</b> &mdash; high membership volume, strong wellness traffic.</p>
        <p style="font-size:10.5px;line-height:1.45;"><b style="color:var(--ocean);">Fishers YMCA</b> &mdash; the branch behind this concept; a natural proof point.</p>
        <p style="font-size:9.5px;color:var(--muted);line-height:1.4;">A 30&#8209;day pilot generates the usage and revenue data to justify association&#8209;wide standardization.</p>
      </div>
    </div>
  </div>
  <div>
  <h3 style="font-size:12.5px;color:var(--ocean);margin-bottom:6px;">A simple path forward</h3>
  <div class="steps">
    <div class="step"><div class="sdot">1</div><div><div class="st">Pilot</div><div class="sd">Place stations at one or two flagship branches. BN handles install, flavors, and service.</div></div></div>
    <div class="step"><div class="sdot">2</div><div><div class="st">Measure</div><div class="sd">Track pours, paid&#8209;drink mix, bottles saved, and net revenue over the 30&#8209;day pilot.</div></div></div>
    <div class="step"><div class="sdot">3</div><div><div class="st">Standardize</div><div class="sd">Roll the proven model across the association as a preferred hydration standard, with central display control.</div></div></div>
  </div>
  </div>
  <div class="contact">
    <div><div class="ct">Let&rsquo;s pick the pilot sites.</div><div class="cs">Bottleless Nation &middot; KUPA Hydration Program</div></div>
    <div class="cb">Next step &middot; site walk</div>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>10</span></div>
</div></div>

<!-- ===== PAGE 11 — PROPOSAL: PILOT PROGRAM ===== -->
<div class="page"><div class="pad">
  <div class="head">
    <span class="kicker">Proposal</span>
    <h2>Pilot Program</h2>
    <p class="lead">A 30&#8209;day pilot at two YMCA locations &mdash; no cost, no risk, and real Portal data to
    decide what comes next. Each site receives a KUPA Station at no charge to the YMCA.</p>
  </div>
  <div class="chain">
    <div class="cstep"><div class="cn">DAY 1</div><div class="ctt">Lunch &amp; Learn</div><div class="csub">At each site, with leadership</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">DAYS 1&ndash;30</div><div class="ctt">Pilot Runs Live</div><div class="csub">Free still water, paid enhancements</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">DAY 30</div><div class="ctt">Portal Review</div><div class="csub">Usage &amp; revenue, together</div><span class="arr">&rsaquo;</span></div>
    <div class="cstep"><div class="cn">DECISION</div><div class="ctt">Scale or Remove</div><div class="csub">Backed by real data</div></div>
  </div>
  <div class="offer">
    <div class="ocard">
      <div class="ocard-h">What Bottleless Nation provides</div>
      <ul class="olist">
        <li><b>Two KUPA Stations</b> &mdash; one at each pilot location, at no charge to the YMCA.</li>
        <li><b>Full installation and all service</b>, handled by Bottleless Nation.</li>
        <li><b>Use of the digital signage</b> for YMCA messaging, giving, and events.</li>
        <li><b>A day-one lunch &amp; learn</b> at each site &mdash; I&rsquo;ll familiarize your leadership on the features, benefits, and how to use the station.</li>
        <li><b>A joint 30-day review</b> in the KUPA Portal &mdash; you, me, and whoever else you&rsquo;d like &mdash; to evaluate usage and funds generated.</li>
        <li><b>A staff &amp; employee discount code</b> provided for the YMCA team.</li>
      </ul>
    </div>
    <div class="ocard">
      <div class="ocard-h ask">What we ask of the YMCA</div>
      <ul class="olist asks">
        <li><b>A prominent location</b> with the most visibility for hydration possible.</li>
        <li><b>A marketing push for awareness</b> &mdash; because it&rsquo;s a new concept and machine, we promote this together as a partnership pilot program.</li>
        <li><b>Support from staff and executives</b> to talk up and champion the new hydration station.</li>
        <li><b>A conversation with marketing &amp; advertising</b> about the potential for advertising revenue after the pilot.</li>
      </ul>
    </div>
  </div>
  <div class="outcome">
    <div class="oc win"><div class="oc-t">If it works</div><div class="oc-d">We review the data together at the 30&#8209;day mark and discuss what a long&#8209;term agreement looks like &mdash; backed by real&#8209;world numbers.</div></div>
    <div class="oc out"><div class="oc-t">If it doesn&rsquo;t</div><div class="oc-d">If the station doesn&rsquo;t generate the revenue and opportunity we&rsquo;d want, Bottleless Nation removes it. No harm, no foul.</div></div>
  </div>
  <div class="foot"><div class="ln"></div><span>Bottleless Nation &middot; KUPA Hydration Program</span><span>11</span></div>
</div></div>

</body></html>"""

with open("/home/claude/guide.html","w") as f:
    f.write(HTML)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto("file:///home/claude/guide.html")
    pg.wait_for_timeout(700)
    os.makedirs("/mnt/user-data/outputs", exist_ok=True)
    pg.pdf(path="/mnt/user-data/outputs/KUPA_Executive_Guide_YMCA_Indianapolis.pdf",
           format="Letter", print_background=True,
           margin={"top":"0","bottom":"0","left":"0","right":"0"})
    b.close()
print("PDF built:", os.path.getsize("/mnt/user-data/outputs/KUPA_Executive_Guide_YMCA_Indianapolis.pdf")//1024, "KB")
