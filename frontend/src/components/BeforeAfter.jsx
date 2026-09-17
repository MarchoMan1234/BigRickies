import { useRef, useState, useCallback } from "react";
import { motion } from "framer-motion";
import { MoveHorizontal } from "lucide-react";
import { IMAGES } from "@/data/site";
import { SectionHeader, Reveal, EASE } from "@/components/motion/Reveal";

const COMPARISONS = [
  { id: "driveway", label: "Concrete driveway", suburb: "Strathdale", img: IMAGES.driveway, service: "Pressure washing" },
  { id: "house", label: "Weatherboard exterior", suburb: "Golden Square", img: IMAGES.houseWash, service: "Soft house wash" },
  { id: "solar", label: "Rooftop solar array", suburb: "Epsom", img: IMAGES.solar, service: "Solar panel clean" },
];

const Slider = ({ item }) => {
  const ref = useRef(null);
  const [pos, setPos] = useState(50);
  const dragging = useRef(false);

  const update = useCallback((clientX) => {
    const r = ref.current.getBoundingClientRect();
    setPos(Math.min(100, Math.max(0, ((clientX - r.left) / r.width) * 100)));
  }, []);

  const onPointerDown = (e) => {
    dragging.current = true;
    ref.current.setPointerCapture(e.pointerId);
    update(e.clientX);
  };
  const onPointerMove = (e) => dragging.current && update(e.clientX);
  const onPointerUp = () => (dragging.current = false);

  return (
    <div
      ref={ref}
      onPointerDown={onPointerDown}
      onPointerMove={onPointerMove}
      onPointerUp={onPointerUp}
      onPointerCancel={onPointerUp}
      className="relative aspect-[16/10] rounded-xl overflow-hidden select-none touch-none cursor-ew-resize border border-white/10 bg-panel"
      data-testid={`before-after-${item.id}`}
    >
      <img src={item.img} alt={`${item.label} before cleaning`} className="absolute inset-0 w-full h-full object-cover" style={{ filter: "saturate(0.35) brightness(0.55) contrast(0.9) sepia(0.45)" }} draggable={false} />
      <div className="absolute inset-0" style={{ clipPath: `inset(0 ${100 - pos}% 0 0)` }}>
        <img src={item.img} alt={`${item.label} after cleaning`} className="absolute inset-0 w-full h-full object-cover" draggable={false} />
      </div>

      <div className="absolute top-0 bottom-0 w-0.5 bg-white shadow-[0_0_20px_rgba(0,0,0,0.6)]" style={{ left: `${pos}%` }}>
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 grid place-items-center w-12 h-12 rounded-full bg-orange text-ink shadow-[0_0_30px_rgba(255,85,0,0.6)] border-4 border-ink">
          <MoveHorizontal size={20} strokeWidth={2.5} />
        </div>
      </div>

      <span className="absolute top-4 left-4 font-mono text-[10px] uppercase tracking-[0.25em] bg-ink/80 backdrop-blur px-3 py-1.5 rounded text-slate-300">Before</span>
      <span className="absolute top-4 right-4 font-mono text-[10px] uppercase tracking-[0.25em] bg-orange px-3 py-1.5 rounded text-ink font-medium">After</span>

      <input
        type="range"
        min="0"
        max="100"
        value={pos}
        onChange={(e) => setPos(Number(e.target.value))}
        aria-label="Compare before and after"
        data-testid={`before-after-range-${item.id}`}
        className="absolute inset-x-0 bottom-0 h-full opacity-0 cursor-ew-resize"
        style={{ pointerEvents: "none" }}
      />
    </div>
  );
};

export const BeforeAfter = () => (
  <section id="results" data-testid="results-section" className="relative py-24 sm:py-32">
    <div className="max-w-7xl mx-auto px-5 sm:px-8">
      <SectionHeader
        id="results"
        eyebrow="The proof"
        lines={["Drag the handle.", <>See the <span className="text-orange">difference.</span></>]}
        right="Every job gets before and after photos sent to you. Here's a taste of what years of Bendigo weather does — and what comes off."
      />
      <div className="grid lg:grid-cols-3 gap-6 sm:gap-8">
        {COMPARISONS.map((c, i) => (
          <motion.div
            key={c.id}
            initial={{ opacity: 0, y: 40 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-8% 0px" }}
            transition={{ duration: 0.9, delay: i * 0.12, ease: EASE }}
          >
            <Slider item={c} />
            <div className="mt-4 flex items-start justify-between gap-4">
              <div>
                <div className="font-display font-extrabold uppercase tracking-tight text-xl text-white">{c.label}</div>
                <div className="text-sm text-slate-500">{c.suburb} · {c.service}</div>
              </div>
              <span className="font-mono text-xs text-slate-500 tracking-widest pt-1">0{i + 1}</span>
            </div>
          </motion.div>
        ))}
      </div>
      <Reveal delay={0.2} className="mt-10 text-center text-xs text-slate-500 font-mono uppercase tracking-widest">
        Interactive comparison · drag or swipe on the image
      </Reveal>
    </div>
  </section>
);
