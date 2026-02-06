import { motion } from "framer-motion";
import "./SparkleBackground.css";

const SPARKLE_COUNT = 18;

const Sparkle = ({
  style,
  delay,
}: {
  style: React.CSSProperties;
  delay: number;
}) => (
  <motion.div
    className="sparkle"
    style={style}
    initial={{ opacity: 0, scale: 0.7 }}
    animate={{ opacity: [0, 1, 0.7, 1, 0], scale: [0.7, 1.1, 1, 1.2, 0.7] }}
    transition={{
      duration: 2.8,
      repeat: Infinity,
      delay,
      ease: "easeInOut",
    }}
  />
);

const SparkleBackground = () => {
  const sparkles = Array.from({ length: SPARKLE_COUNT }).map((_, i) => {
    const top = Math.random() * 100;
    const left = Math.random() * 100;
    const size = 8 + Math.random() * 10;
    const delay = Math.random() * 2.5;
    return (
      <Sparkle
        key={i}
        style={{
          top: `${top}%`,
          left: `${left}%`,
          width: size,
          height: size,
          filter: "blur(0.5px)",
        }}
        delay={delay}
      />
    );
  });
  return <div className="sparkle-bg">{sparkles}</div>;
};

export default SparkleBackground;
