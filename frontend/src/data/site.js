import { Droplets, Sparkles, ArrowDownToLine, LayoutGrid, Waves, Eraser, Home, Wrench, Sun, Trash2 } from "lucide-react";

export const BUSINESS = {
  name: "Big Rickie's Pressure Washing & External Cleaning",
  short: "Big Rickie's",
  phone: "0451 463 990",
  phoneRaw: "0451463990",
  location: "Flora Hill, Bendigo VIC 3550",
  rating: "5.0",
  reviewCount: 6,
  hours: "Mon – Sat, 7am – 6pm",
  abn: "26 148 964 504",
  reviewUrl: "https://g.page/r/CTXzJezn1bGfEBM/review?utm_source=gbp&utm_medium=reviews&utm_campaign=qr",
};

export const IMAGES = {
  hero: "https://customer-assets-lqy194kg.emergentagent.net/job_bendigo-exterior-pro/artifacts/90qcnctv_att.z2-mMXCY8Ry5NoXymZEzY2kxl_o4v3e7AX91lnBj20s.jpeg",
  tradie: "https://customer-assets-lqy194kg.emergentagent.net/job_bendigo-exterior-pro/artifacts/7frfjztg_att.u36a_i76UmzSC6p15CY1-m3fhdUlcUk2O6Dj--ATCHo.jpeg",
  trailer: "https://customer-assets-lqy194kg.emergentagent.net/job_bendigo-exterior-pro/artifacts/z5p3fjz1_att.sywGl_wmLxv-mB7gaaBVaNwf6ea-zjbC5Bq_U7WC0y4%20%281%29.jpeg",
  trailerClose: "https://customer-assets-lqy194kg.emergentagent.net/job_bendigo-exterior-pro/artifacts/umzvtydr_att.sAQnewxW-3QPfX5jZazxn-ooyNH2zWDHIV7wDw603Go.jpeg",
  drivewayHalf: "https://customer-assets-lqy194kg.emergentagent.net/job_bendigo-exterior-pro/artifacts/n93zk2ji_att.fc3x8C4X4uyLZ7HUERjV2x-qTeJEI0-qAYAT_6Uh7lw.jpeg",
  surfaceClean: "https://customer-assets-lqy194kg.emergentagent.net/job_bendigo-exterior-pro/artifacts/cc1pm1dy_att.nLtsEFPWV7TRyM7IGdc_A1P7irVrZ_lc0EdgnrDX1MA.jpeg",
};

export const GALLERY = [
  { id: "driveway-half", src: IMAGES.drivewayHalf, title: "Half way there", sub: "Concrete driveway — dirty on the left, done on the right", span: "lg:col-span-2 lg:row-span-2", aspect: "aspect-[16/10] lg:aspect-auto" },
  { id: "trailer-close", src: IMAGES.trailerClose, title: "The rig", sub: "Fully self-contained — 1000L water, petrol pump, cold water", span: "", aspect: "aspect-[4/3] lg:aspect-auto" },
  { id: "surface-clean", src: IMAGES.surfaceClean, title: "Surface cleaning", sub: "Flat surface cleaner leaves no streaks or zebra stripes", span: "", aspect: "aspect-[4/3] lg:aspect-auto" },
  { id: "hero-driveway", src: IMAGES.hero, title: "Kerb to garage", sub: "Full driveway restore, Bendigo", span: "", aspect: "aspect-[4/3] lg:aspect-auto" },
  { id: "trailer", src: IMAGES.trailer, title: "Ready to roll", sub: "Big Rickie's trailer on the road", span: "", aspect: "aspect-[4/3] lg:aspect-auto" },
  { id: "rickie", src: IMAGES.tradie, title: "Rickie himself", sub: "The bloke who turns up to every job", span: "", aspect: "aspect-[4/3] lg:aspect-auto" },
];

export const SERVICES = [
  { id: "pressure-washing", title: "Pressure Washing", icon: Droplets, blurb: "Driveways, paths, patios, retaining walls and paving blasted back to bare, clean surface.", features: ["Driveways & paths", "Paving & pool surrounds", "Retaining walls & fences"] },
  { id: "glass-mirror", title: "Glass & Mirror Cleaning", icon: Sparkles, blurb: "Streak-free glass, shopfronts, balustrades and mirrors using pure-water and squeegee technique.", features: ["Shopfronts & balustrades", "Pool fencing", "Pure-water finish"] },
  { id: "gutter-cleaning", title: "Gutter Cleaning", icon: ArrowDownToLine, blurb: "Leaves, sludge and debris cleared, downpipes flushed — so the next Bendigo storm goes where it should.", features: ["Full gutter clear-out", "Downpipe flush", "Before/after photos supplied"] },
  { id: "window-cleaning", title: "Window Cleaning", icon: LayoutGrid, blurb: "Inside and out, frames, sills and tracks. Single storey and two storey with water-fed poles.", features: ["Interior & exterior", "Frames, sills & tracks", "Two-storey capable"] },
  { id: "soft-wash", title: "Soft Wash", icon: Waves, blurb: "Low-pressure chemical wash that kills mould, lichen and algae at the root on delicate surfaces.", features: ["Roofs, render & Colorbond", "Kills mould at the source", "Longer-lasting results"] },
  { id: "black-spot", title: "Black Spot Concrete Removal", icon: Eraser, blurb: "Those stubborn black lichen spots on concrete? Specialist treatment that pressure alone won't shift.", features: ["Lichen & black spot", "Specialist treatment", "Concrete, pavers & stone"] },
  { id: "soft-house-wash", title: "Soft House Wash", icon: Home, blurb: "Whole-house exterior wash — weatherboard, brick, render, eaves and gutters — without damaging paint.", features: ["Weatherboard, brick & render", "Eaves & gutter exteriors", "Paint-safe process"] },
  { id: "drain-unblocking", title: "Drain Unblocking", icon: Wrench, blurb: "Stormwater drains and downpipes cleared with high-pressure jetting so water flows freely again.", features: ["Stormwater drains", "Downpipe blockages", "High-pressure jetting"] },
  { id: "solar-panels", title: "Solar Panel Cleaning", icon: Sun, blurb: "Dust, bird droppings and grime cut your output. Pure-water clean restores panel efficiency.", features: ["Pure-water, no chemicals", "Boosts output", "Safe roof access"] },
  { id: "bin-cleaning", title: "Bin Cleaning", icon: Trash2, blurb: "Wheelie bins washed, sanitised and deodorised on the kerb — no more maggots, no more stink on collection day.", features: ["Wash & sanitise", "Deodorised & pest-free", "One-off or regular schedule"] },
];

export const STATS = [
  { value: 100, suffix: "%", label: "Satisfaction guaranteed", sub: "Not happy? We come back." },
  { value: 5, decimals: 1, label: "Google rating", sub: `${BUSINESS.reviewCount} five-star reviews` },
  { value: 24, suffix: "h", label: "Quote turnaround", sub: "Usually same day" },
  { value: 4000, prefix: "", suffix: "psi", label: "Commercial-grade gear", sub: "Cold water units" },
];

export const CHAPTERS = [
  { n: "01", title: "Local, not a franchise", body: "Rickie lives in Flora Hill. You call, Rickie answers. No call centres, no subcontractors turning up in a van you've never seen." },
  { n: "02", title: "The right pressure for the surface", body: "Pressure isn't always the answer. Weatherboard, render and roofs get a soft wash. Concrete gets the full send. Knowing the difference is the job." },
  { n: "03", title: "Fixed quotes, no surprises", body: "You get a price before we start, and that's the price you pay. Photos before and after on every job." },
];

export const REVIEWS = [
  { name: "Sarah M.", suburb: "Strathdale", text: "Rickie did our driveway, paths and the whole front of the house. Honestly looks like a new build. Turned up on time, cleaned up after himself, great price.", service: "Soft house wash + driveway" },
  { name: "Dave & Kerry T.", suburb: "Kangaroo Flat", text: "Had black spot all over the pavers around the pool for years. Two other blokes said it couldn't be shifted. Rickie got it off. Legend.", service: "Black spot removal" },
  { name: "Michelle R.", suburb: "Epsom", text: "Gutters were overflowing every storm. Rickie cleared the lot, flushed the downpipes and sent me photos of the before and after. Highly recommend.", service: "Gutter cleaning" },
  { name: "James P.", suburb: "Golden Square", text: "Solar output jumped noticeably after the clean. Quick to quote, easy to deal with, fair price. Will be booking yearly.", service: "Solar panel cleaning" },
];

export const SUBURBS = [
  "Flora Hill", "Bendigo CBD", "Strathdale", "Kennington", "Epsom", "Golden Square", "Eaglehawk",
  "Strathfieldsaye", "Kangaroo Flat", "Spring Gully", "White Hills", "California Gully", "Huntly",
  "Maiden Gully", "Junortoun", "Quarry Hill", "Long Gully", "North Bendigo", "East Bendigo", "Ironbark",
  "Ascot", "Jackass Flat", "Big Hill", "Marong", "Lockwood", "Axedale", "Heathcote", "Castlemaine",
];

export const FAQS = [
  { q: "How much does pressure washing cost in Bendigo?", a: "Most residential driveways land between $250 and $550 depending on size and how heavy the build-up is. Whole-house soft washes typically run $600 to $1,400. Every quote is fixed-price and free — send us a few photos or we'll pop out and measure up." },
  { q: "Will pressure washing damage my house or paint?", a: "Not the way we do it. High pressure is only used on hard surfaces like concrete and pavers. Weatherboard, render, brick, Colorbond and roofs get a low-pressure soft wash with biodegradable cleaning agents that do the work chemically instead of mechanically." },
  { q: "What's the difference between soft washing and pressure washing?", a: "Pressure washing uses force (up to 4000psi) to physically blast grime off durable surfaces. Soft washing uses low pressure — about the same as a garden hose — with a specialist solution that kills mould, algae and lichen at the root, so it stays cleaner for longer. Most houses need a mix of both." },
  { q: "Do I need to be home?", a: "Nope. As long as we've got access to an outdoor tap and power point, you can go about your day. We'll send before and after photos when we're done." },
  { q: "What if it rains on the day?", a: "Light rain is usually fine for exterior cleaning — it actually helps rinse. Heavy rain or storms and we'll reschedule at no cost. We'll always text ahead." },
  { q: "Are you insured?", a: "Yes — fully insured with public liability cover. Happy to provide a certificate of currency for commercial and strata jobs." },
  { q: "Which areas do you cover?", a: "All of Bendigo and surrounds — Flora Hill, Strathdale, Kennington, Epsom, Golden Square, Eaglehawk, Kangaroo Flat, Strathfieldsaye, Maiden Gully, Huntly and more. Further out? Give us a call, we regularly travel to Castlemaine, Heathcote and Marong." },
];

export const NAV_LINKS = [
  { label: "Services", href: "services" },
  { label: "Gallery", href: "gallery" },
  { label: "Reviews", href: "reviews" },
  { label: "Areas", href: "areas" },
  { label: "FAQ", href: "faq" },
];
