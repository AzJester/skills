# MCBranding HTML Patterns

Copy-paste foundations for HTML pages, dashboards, and web artifacts. All system fonts, no external dependencies, prints cleanly.

## Token Block

```css
:root{
  --deep:#051C2C;
  --electric:#2251FF;
  --cyan:#00A9F4;
  --paper:#FFFFFF;
  --mist:#F0F0F0;
  --line:#D0D0D0;
  --ink:#333333;
  --mid:#757575;
  --serif:Georgia, "Times New Roman", serif;
  --sans:Arial, Helvetica, sans-serif;
  --mono:"Courier New", Courier, monospace;
}
body{font-family:var(--sans);color:var(--ink);background:var(--paper);
     font-size:15px;line-height:1.6;}
a{color:var(--electric);}
.wrap{max-width:1060px;margin:0 auto;padding:0 32px;}
```

## Cover / Hero Band

```css
.cover{background:linear-gradient(160deg,#051C2C 0%,#082A42 100%);
       color:var(--paper);padding:88px 0 72px;}
.cover h1{font-family:var(--serif);font-weight:700;
          font-size:clamp(44px,7vw,84px);line-height:0.98;}
.cover .sub{font-family:var(--serif);font-size:clamp(20px,2.6vw,28px);
            color:#DCE6EE;max-width:640px;}
.cover .rule{width:72px;height:4px;background:var(--electric);margin:36px 0 28px;}
```

## Kicker

```css
.kicker{font-family:var(--sans);font-size:12px;letter-spacing:0.16em;
        text-transform:uppercase;color:var(--electric);font-weight:700;}
```

On dark grounds, kickers switch to `var(--cyan)`.

## Section Head

```css
.sec-head{border-top:1px solid var(--line);padding-top:22px;margin-bottom:30px;
          display:flex;align-items:baseline;gap:18px;}
.sec-num{font-family:var(--mono);color:var(--electric);font-size:14px;}
h2{font-family:var(--serif);font-weight:700;color:var(--deep);
   font-size:clamp(26px,3.4vw,36px);line-height:1.1;}
```

## Exhibit Frame

```css
.exhibit{border:1px solid var(--line);margin:30px 0 38px;background:var(--paper);}
.ex-head{padding:16px 22px 0;}
.ex-kicker{font-size:11px;letter-spacing:0.16em;text-transform:uppercase;
           color:var(--electric);}
.ex-title{font-family:var(--serif);font-weight:700;color:var(--deep);
          font-size:18px;margin-top:6px;}
.ex-unit{font-size:12.5px;color:var(--mid);margin-top:3px;}
.ex-body{padding:22px;}
.ex-src{border-top:1px solid var(--mist);padding:10px 22px 12px;
        font-size:11.5px;color:var(--mid);}
```

## Horizontal Bar Row

```css
.bar-row{display:grid;grid-template-columns:110px 1fr;align-items:center;
         gap:14px;margin:12px 0;}
.bar-row .lab{font-size:13px;color:var(--ink);text-align:right;}
.bar-track{position:relative;height:26px;}
.bar{height:100%;display:flex;align-items:center;position:relative;}
.bar .val{font-size:12.5px;font-weight:700;color:var(--deep);
          position:absolute;left:100%;margin-left:8px;white-space:nowrap;}
.baseline{border-left:1px solid var(--deep);position:absolute;top:0;bottom:0;left:0;}
```

Set each `.bar` width as a percentage and its background from the series order in `exhibits.md`.

## Table

```css
table{width:100%;border-collapse:collapse;font-size:13.5px;}
th{text-align:left;font-size:11px;letter-spacing:0.13em;text-transform:uppercase;
   color:var(--mid);border-bottom:1px solid var(--deep);padding:8px 10px;}
td{border-bottom:1px solid var(--mist);padding:10px;}
```

For heavier data tables, use a Deep Blue header row with white text and `#F0F0F0` alternating rows instead.

## Callout

```css
.callout{background:var(--mist);border-left:3px solid var(--electric);
         padding:14px 18px;font-size:13px;max-width:78ch;}
```

## Quality Floor

- Responsive to mobile: collapse multi-column grids under 720px, drop `.wrap` padding to 20px
- `html{scroll-behavior:smooth;}` gated behind `@media (prefers-reduced-motion: reduce)`
- Visible focus: `outline:2px solid var(--electric);outline-offset:2px;`
- Print: force color with `print-color-adjust:exact`, avoid page breaks inside `.exhibit`
- Respect the contrast table in `colors.md` for every text-on-color decision
