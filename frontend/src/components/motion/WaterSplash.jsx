import { useEffect, useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { motion, AnimatePresence } from "framer-motion";

const rand = (a, b) => a + Math.random() * (b - a);

export const WaterSplash = ({ originRef, count = 90, delay = 0.5, life = 2600 }) => {
  const [alive, setAlive] = useState(true);
  const [origin, setOrigin] = useState(null);

  useEffect(() => {
    const el = originRef?.current;
    const r = el ? el.getBoundingClientRect() : null;
    setOrigin(r ? { x: r.left + r.width / 2, y: r.top + r.height / 2 } : { x: 120, y: 60 });
    const t = setTimeout(() => setAlive(false), delay * 1000 + life);
    return () => clearTimeout(t);
  }, [originRef, delay, life]);

  const drops = useMemo(() => {
    const reach = Math.hypot(window.innerWidth, window.innerHeight) * 1.05;
    return Array.from({ length: count }, (_, i) => {
      const angle = rand(0, Math.PI * 2);
      const dist = rand(reach * 0.25, reach);
      const size = rand(6, 22);
      return {
        id: i,
        x: Math.cos(angle) * dist,
        y: Math.sin(angle) * dist,
        fall: rand(60, 220),
        size,
        w: size * rand(1.2, 3),
        dur: rand(1.1, 1.9),
        d: delay + rand(0, 0.35),
        rot: (angle * 180) / Math.PI,
        color: i % 5 === 0 ? "#ffffff" : i % 3 === 0 ? "#1B72D9" : "#6BBCFD",
      };
    });
  }, [count, delay]);

  if (!origin) return null;

  return createPortal(
    <AnimatePresence>
      {alive && (
        <motion.div
          className="fixed inset-0 z-[95] pointer-events-none overflow-hidden"
          exit={{ opacity: 0 }}
          transition={{ duration: 0.4 }}
          aria-hidden
          data-testid="logo-water-splash"
        >
          <motion.span
            className="absolute rounded-full"
            style={{ left: origin.x, top: origin.y, translateX: "-50%", translateY: "-50%", background: "radial-gradient(circle, rgba(107,188,253,0.45) 0%, rgba(27,114,217,0.25) 40%, rgba(27,114,217,0) 70%)" }}
            initial={{ width: 40, height: 40, opacity: 1 }}
            animate={{ width: 3200, height: 3200, opacity: 0 }}
            transition={{ duration: 1.6, delay, ease: "easeOut" }}
          />
          <motion.span
            className="absolute rounded-full border-[6px] border-cyanglow/80"
            style={{ left: origin.x, top: origin.y, translateX: "-50%", translateY: "-50%" }}
            initial={{ width: 20, height: 20, opacity: 1 }}
            animate={{ width: 3000, height: 3000, opacity: 0 }}
            transition={{ duration: 1.4, delay, ease: "easeOut" }}
          />
          <motion.span
            className="absolute rounded-full border-2 border-white/70"
            style={{ left: origin.x, top: origin.y, translateX: "-50%", translateY: "-50%" }}
            initial={{ width: 20, height: 20, opacity: 1 }}
            animate={{ width: 2400, height: 2400, opacity: 0 }}
            transition={{ duration: 1.2, delay: delay + 0.15, ease: "easeOut" }}
          />
          {drops.map((p) => (
            <motion.span
              key={p.id}
              className="absolute rounded-full"
              style={{ left: origin.x, top: origin.y, width: p.w, height: p.size, background: p.color, boxShadow: `0 0 12px ${p.color}` }}
              initial={{ x: 0, y: 0, opacity: 0, scale: 0.2, rotate: p.rot }}
              animate={{
                x: [0, p.x * 0.6, p.x, p.x * 1.05],
                y: [0, p.y * 0.7, p.y, p.y + p.fall],
                opacity: [0, 1, 0.9, 0],
                scale: [0.2, 1, 0.9, 0.3],
              }}
              transition={{ duration: p.dur, delay: p.d, ease: ["easeOut", "easeOut", "easeIn"], times: [0, 0.35, 0.7, 1] }}
            />
          ))}
        </motion.div>
      )}
    </AnimatePresence>,
    document.body
  );
};
