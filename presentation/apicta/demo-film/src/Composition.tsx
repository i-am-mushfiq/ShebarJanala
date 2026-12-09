import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadHind } from "@remotion/google-fonts/HindSiliguri";

const { fontFamily: inter } = loadInter("normal", {
  weights: ["400", "600", "700"],
  subsets: ["latin"],
});
const { fontFamily: hind } = loadHind("normal", {
  weights: ["500", "600", "700"],
  subsets: ["bengali", "latin"],
});
export const SANS = `${inter}, ${hind}, sans-serif`;

export const FPS = 30;
export const s = (sec: number) => Math.round(sec * FPS);
// Apple-like ease: slow in, long glide out.
export const EASE = Easing.bezier(0.22, 1, 0.36, 1);
export const EASE_IO = Easing.bezier(0.65, 0, 0.35, 1);

export const ramp = (f: number, from: number, to: number, a: number, b: number, e = EASE) =>
  interpolate(f, [from, to], [a, b], {
    easing: e,
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

/** Fade + lift + unblur in, fade out: the Apple title move. */
export const Title: React.FC<{
  children: React.ReactNode;
  dur: number;
  size?: number;
  weight?: number;
  color?: string;
  align?: "left" | "center";
  style?: React.CSSProperties;
  delay?: number;
}> = ({ children, dur, size = 72, weight = 600, color = "#F5F5F7", align = "center", style, delay = 0 }) => {
  const f = useCurrentFrame() - delay;
  const inA = ramp(f, 0, 22, 0, 1);
  const outA = ramp(f, dur - 14, dur, 1, 0, EASE_IO);
  return (
    <div
      style={{
        fontFamily: SANS,
        fontSize: size,
        fontWeight: weight,
        letterSpacing: "-0.02em",
        lineHeight: 1.1,
        color,
        textAlign: align,
        opacity: inA * outA,
        transform: `translateY(${(1 - inA) * 24}px)`,
        filter: `blur(${(1 - inA) * 10}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

/** A floating phone with a recorded screen inside. */
const Phone: React.FC<{
  src: string;
  trim: number; // seconds cut from the start of the clip
  cuts?: { at: number; trim: number }[]; // jump cuts: at scene-second `at`, continue from clip-second `trim`
  width?: number;
  rx?: number;
  ry?: number;
  rz?: number;
}> = ({ src, trim, cuts = [], width = 430, rx = 0, ry = 0, rz = 0 }) => {
  const parts = [{ at: 0, trim }, ...cuts];
  const h = (width * 2400) / 1080;
  const bezel = width * 0.035;
  return (
    <div style={{ perspective: 2400 }}>
      <div
        style={{
          width: width + bezel * 2,
          height: h + bezel * 2,
          borderRadius: width * 0.15,
          padding: bezel,
          background: "linear-gradient(145deg, #3a3d42 0%, #0d0e10 45%, #1c1d20 100%)",
          boxShadow:
            "0 0 0 2px #45484e inset, 0 60px 120px rgba(0,0,0,0.65), 0 0 2px rgba(255,255,255,0.25)",
          transform: `rotateX(${rx}deg) rotateY(${ry}deg) rotateZ(${rz}deg)`,
          transformStyle: "preserve-3d",
        }}
      >
        <div
          style={{
            width,
            height: h,
            borderRadius: width * 0.12,
            overflow: "hidden",
            position: "relative",
            background: "#000",
          }}
        >
          {parts.map((p, i) => {
            const next = parts[i + 1];
            return (
              <Sequence
                key={i}
                from={s(p.at)}
                durationInFrames={next ? s(next.at) - s(p.at) : undefined}
                layout="none"
              >
                <OffthreadVideo
                  src={staticFile(src)}
                  trimBefore={s(p.trim)}
                  muted
                  style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
                />
              </Sequence>
            );
          })}
          {/* glass sheen */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              background:
                "linear-gradient(120deg, rgba(255,255,255,0.10) 0%, rgba(255,255,255,0) 35%)",
            }}
          />
        </div>
      </div>
    </div>
  );
};

export const Glow: React.FC<{ x?: string; y?: string; color?: string; o?: number }> = ({
  x = "50%",
  y = "55%",
  color = "18,140,110",
  o = 1,
}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse 45% 55% at ${x} ${y}, rgba(${color},${0.38 * o}) 0%, rgba(${color},0) 70%)`,
    }}
  />
);

/** The app icon on its white rounded tile, as in the store banner. */
export const AppIcon: React.FC<{ size: number; delay?: number; light?: boolean }> = ({ size, delay = 0, light }) => {
  const f = useCurrentFrame() - delay;
  const a = light ? 1 : ramp(f, 0, 22, 0, 1);
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: size * 0.225,
        background: "#FFFFFF",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: light ? "0 24px 60px rgba(11,60,93,0.18)" : "0 0 60px rgba(48,209,140,0.25)",
        opacity: a,
        transform: `scale(${0.9 + a * 0.1})`,
        flexShrink: 0,
      }}
    >
      <Img src={staticFile("app-icon.png")} style={{ width: size * 0.92, height: size * 0.92 }} />
    </div>
  );
};

/* ---------- Scenes ---------- */

const Intro: React.FC<{ dur: number }> = ({ dur }) => (
  <AbsoluteFill style={{ background: "#000", justifyContent: "center", alignItems: "center" }}>
    <Sequence durationInFrames={s(1.9)} layout="none">
      <Title dur={s(1.9)} size={84}>
        Help exists.
      </Title>
    </Sequence>
    <Sequence from={s(1.9)} durationInFrames={dur - s(1.9)} layout="none">
      <Title dur={dur - s(1.9)} size={84}>
        Finding it shouldn’t be hard.
      </Title>
    </Sequence>
  </AbsoluteFill>
);

const Reveal: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const rise = ramp(f, 0, s(1.6), 1, 0);
  const out = ramp(f, dur - 12, dur, 1, 0, EASE_IO);
  return (
    <AbsoluteFill style={{ background: "#000", opacity: out }}>
      <Glow x="66%" y="52%" o={1 - rise * 0.8} />
      <AbsoluteFill style={{ flexDirection: "row", alignItems: "center" }}>
        <div style={{ width: "58%", paddingLeft: 160 }}>
          <Title dur={dur + 20} size={36} weight={500} color="#A1A1A6" align="left" delay={4}>
            Introducing
          </Title>
          <div style={{ display: "flex", alignItems: "center", gap: 32, marginTop: 18 }}>
            <AppIcon size={124} delay={10} />
            <Title dur={dur + 20} size={104} weight={700} align="left" delay={14}>
              Nagorik Shathi
            </Title>
          </div>
          <Title dur={dur + 20} size={40} weight={500} color="#A1A1A6" align="left" delay={24} style={{ marginTop: 24 }}>
            Find the help you can get.
          </Title>
        </div>
        <div
          style={{
            width: "42%",
            display: "flex",
            justifyContent: "center",
            transform: `translateY(${60 + rise * 700}px)`,
          }}
        >
          <Phone src="clips/home.mp4" trim={0.3} width={330} rx={8 + rise * 20} ry={-16 + rise * 10} rz={2} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Ask: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const push = ramp(f, 0, dur, 0, 1, Easing.linear);
  const fadeIn = ramp(f, 0, 14, 0, 1);
  const out = ramp(f, dur - 12, dur, 1, 0, EASE_IO);
  return (
    <AbsoluteFill style={{ background: "#000", opacity: fadeIn * out }}>
      <Glow x="34%" y="55%" color="47,95,154" />
      <AbsoluteFill style={{ flexDirection: "row", alignItems: "center" }}>
        <div style={{ width: "58%", display: "flex", justifyContent: "center" }}>
          <div style={{ transform: `scale(${1 + push * 0.08})` }}>
            <Phone src="clips/chat.mp4" trim={3.4} cuts={[{ at: 3.0, trim: 12.4 }]} width={380} rx={4} ry={12 - push * 6} />
          </div>
        </div>
        <div style={{ width: "42%", paddingRight: 140 }}>
          <Title dur={dur} size={76} weight={700} align="left" delay={10}>
            Just say
            <br />
            what happened.
          </Title>
          <Title dur={dur} size={38} weight={500} color="#A1A1A6" align="left" delay={26} style={{ marginTop: 22 }}>
            In your own words.
          </Title>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Why: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ramp(f, 0, dur, 0, 1, Easing.linear);
  const fadeIn = ramp(f, 0, 14, 0, 1);
  const out = ramp(f, dur - 12, dur, 1, 0, EASE_IO);
  return (
    <AbsoluteFill style={{ background: "#000", opacity: fadeIn * out }}>
      <Glow x="62%" y="60%" color="31,122,70" />
      {/* close-up: big phone, tilted, cropped by the frame */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `translate(${300 - t * 60}px, ${170 - t * 80}px)` }}>
          <Phone src="clips/detail.mp4" trim={3.0} width={620} rx={28} ry={-18} rz={14} />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 150 }}>
        <Title dur={dur} size={76} weight={700} align="left" delay={12}>
          See what you
          <br />
          qualify for.
        </Title>
        <Title dur={dur} size={76} weight={700} align="left" color="#30D158" delay={34}>
          And why.
        </Title>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Catalogue: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const fadeIn = ramp(f, 0, 14, 0, 1);
  const out = ramp(f, dur - 12, dur, 1, 0, EASE_IO);
  const slide = ramp(f, 0, s(1.2), 1, 0);
  return (
    <AbsoluteFill style={{ background: "#000", opacity: fadeIn * out }}>
      <Glow y="62%" color="47,95,154" o={0.8} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 90 }}>
        <Title dur={dur} size={80} weight={700} delay={4}>
          59 services. One place.
        </Title>
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          flexDirection: "row",
          justifyContent: "center",
          alignItems: "flex-end",
          gap: 70,
          top: 300,
        }}
      >
        {[
          { src: "clips/progs.mp4", trim: 0.5, ry: 18, y: 90 },
          { src: "clips/detail.mp4", trim: 0.2, ry: 0, y: 10 },
          { src: "clips/chat.mp4", trim: 14, ry: -18, y: 90 },
        ].map((p, i) => (
          <div key={i} style={{ transform: `translateY(${p.y + slide * (500 + i * 120)}px)` }}>
            <Phone src={p.src} trim={p.trim} width={400} rx={6} ry={p.ry} />
          </div>
        ))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Promise_: React.FC<{ dur: number }> = ({ dur }) => (
  <AbsoluteFill style={{ background: "#000", justifyContent: "center", alignItems: "center" }}>
    <Title dur={dur} size={92} weight={700}>
      Rules decide.
    </Title>
    <Title dur={dur} size={92} weight={700} color="#86868B" delay={18}>
      AI never does.
    </Title>
  </AbsoluteFill>
);

const EndCard: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const a = ramp(f, 0, 24, 0, 1);
  return (
    <AbsoluteFill style={{ background: "#F5F5F7", justifyContent: "center", alignItems: "center", opacity: ramp(f, 0, 10, 0, 1) }}>
      <div style={{ opacity: a, transform: `scale(${0.96 + a * 0.04})`, filter: `blur(${(1 - a) * 8}px)`, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <AppIcon size={200} light />
        <div style={{ fontFamily: SANS, fontSize: 96, fontWeight: 700, letterSpacing: "-0.02em", color: "#0B3C5D", marginTop: 40 }}>
          Nagorik Shathi
        </div>
      </div>
      <Title dur={dur + 30} size={40} weight={500} color="#3A3A3C" delay={16} style={{ marginTop: 22 }}>
        Find the help you can get.
      </Title>
      <Title dur={dur + 30} size={26} weight={500} color="#86868B" delay={26} style={{ marginTop: 30 }}>
        Android · Bangladesh · APICTA 2026
      </Title>
    </AbsoluteFill>
  );
};

/* ---------- Timeline ---------- */

const SCENES: { C: React.FC<{ dur: number }>; dur: number }[] = [
  { C: Intro, dur: s(3.6) },
  { C: Reveal, dur: s(4.2) },
  { C: Ask, dur: s(6.2) },
  { C: Why, dur: s(6.0) },
  { C: Catalogue, dur: s(3.8) },
  { C: Promise_, dur: s(2.6) },
  { C: EndCard, dur: s(3.6) },
];
export const TOTAL = SCENES.reduce((a, b) => a + b.dur, 0);

/* Voice-over: owner's recording, loudness-normalised to -16 LUFS (public/vo-app.wav), laid in as one take. */
const VO_START = 0.3;
// Speech spans in the recording (seconds), from silence detection at -38 dB; the music dips under each.
const VO_SPANS: [number, number][] = [
  [0, 1.16], [1.49, 3.76], [4.2, 5.67], [5.93, 7.1], [7.53, 8.48], [8.77, 9.54], [9.91, 11.01], [11.33, 13.3],
  [13.64, 16.49], [16.99, 18.43], [18.83, 20.03], [20.29, 21.09], [21.47, 22.33], [22.78, 24.14], [24.52, 25.48], [25.86, 27.4],
];
const MUSIC_UNDER = 0.55; // music under the voice
const MUSIC_OPEN = 1.0;
const musicVolume = (f: number) => {
  const t = f / FPS - VO_START;
  // distance (s) to the nearest speech span; 0 inside one
  let d = Infinity;
  for (const [a, b] of VO_SPANS) d = Math.min(d, t < a ? a - t : t > b ? t - b : 0);
  const k = interpolate(d, [0.15, 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return MUSIC_UNDER + (MUSIC_OPEN - MUSIC_UNDER) * k;
};

export const LaunchFilm: React.FC = () => {
  let at = 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("music-app.wav")} volume={musicVolume} />
      <Sequence from={s(VO_START)} layout="none">
        <Audio src={staticFile("vo-app.wav")} volume={1} />
      </Sequence>
      {SCENES.map(({ C, dur }, i) => {
        const from = at;
        at += dur;
        return (
          <Sequence key={i} from={from} durationInFrames={dur} name={C.name}>
            <C dur={dur} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

