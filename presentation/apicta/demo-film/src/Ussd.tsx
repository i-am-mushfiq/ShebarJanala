import React from "react";
import { AbsoluteFill, Audio, Easing, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { loadFont as loadVT } from "@remotion/google-fonts/VT323";
import { AppIcon, EASE, EASE_IO, FPS, Glow, SANS, Title, ramp, s } from "./Composition";

const { fontFamily: lcdFont } = loadVT("normal", { weights: ["400"], subsets: ["latin"] });

/* ---------------- The USSD session, as timed events (seconds from film start) ---------------- */

const CODE = "*1234#"; // placeholder short code: no aggregator is contracted yet
const NID = "1987456321"; // demo number, not a real person
const MENU = ["Nagorik Sathi", "1. Check my benefit status", "2. Report an issue", "3. My issue reports"];
const RESULT = ["Programme: Widow Allowance (active)", "Last paid: TK 700 on 2026-11-05", "Next scheduled: TK 700 on 2026-12-05"];

const T = {
  dialStart: 10.0,
  call: 12.3,
  menu: 14.4,
  reply1: 16.6,
  send1: 17.4,
  prompt: 18.0,
  nidStart: 18.6,
  send2: 21.0,
  result: 21.6,
};
const DIAL_STEP = 0.34;
const NID_STEP = 0.2;

type Press = { at: number; key: string };
const PRESSES: Press[] = [
  ...CODE.split("").map((c, i) => ({ at: T.dialStart + i * DIAL_STEP, key: c })),
  { at: T.call, key: "call" },
  { at: T.reply1, key: "1" },
  { at: T.send1, key: "lsoft" },
  ...NID.split("").map((c, i) => ({ at: T.nidStart + i * NID_STEP, key: c })),
  { at: T.send2, key: "lsoft" },
];

const typed = (text: string, start: number, step: number, t: number) =>
  text.slice(0, Math.max(0, Math.min(text.length, Math.floor((t - start) / step) + 1)));

const Dots: React.FC<{ t: number }> = ({ t }) => <>{".".repeat(1 + (Math.floor(t * 3) % 3))}</>;

/** What the monochrome screen shows at time t. */
const Lcd: React.FC<{ t: number }> = ({ t }) => {
  const line = (txt: React.ReactNode, k: number, extra?: React.CSSProperties) => (
    <div key={k} style={{ whiteSpace: "nowrap", ...extra }}>
      {txt}
    </div>
  );
  let body: React.ReactNode;
  let soft: [string, string] = ["Menu", "Names"];
  if (t < T.dialStart) {
    body = (
      <div style={{ textAlign: "center", marginTop: 34 }}>
        <div style={{ fontSize: 64, lineHeight: 1 }}>9:41</div>
        <div style={{ fontSize: 22, marginTop: 6 }}>Bangladesh</div>
      </div>
    );
  } else if (t < T.call + 0.15) {
    body = <div style={{ fontSize: 46, textAlign: "right", marginTop: 66 }}>{typed(CODE, T.dialStart, DIAL_STEP, t)}</div>;
    soft = ["Call", "Clear"];
  } else if (t < T.menu) {
    body = (
      <div style={{ fontSize: 26, marginTop: 50, textAlign: "center" }}>
        USSD request
        <br />
        <Dots t={t} />
      </div>
    );
    soft = ["", "Cancel"];
  } else if (t < T.send1 + 0.2) {
    body = (
      <div style={{ fontSize: 20, lineHeight: 1.16 }}>
        {MENU.map((m, i) => line(m, i, i === 0 ? { fontSize: 22, borderBottom: "2px solid #22301a", marginBottom: 3 } : {}))}
        <div style={{ marginTop: 8, borderTop: "1px dashed #22301a", paddingTop: 4 }}>
          Reply: {t >= T.reply1 ? "1" : ""}
          <span style={{ opacity: Math.floor(t * 2) % 2 ? 1 : 0 }}>_</span>
        </div>
      </div>
    );
    soft = ["Send", "Back"];
  } else if (t < T.send2 + 0.2) {
    body = (
      <div style={{ fontSize: 22, lineHeight: 1.2 }}>
        {t < T.prompt ? (
          <div style={{ marginTop: 50, textAlign: "center" }}>
            Please wait
            <Dots t={t} />
          </div>
        ) : (
          <>
            {line("Enter your National", 0)}
            {line("ID number:", 1)}
            <div style={{ marginTop: 10, fontSize: 30, borderBottom: "2px solid #22301a" }}>
              {t >= T.nidStart ? typed(NID, T.nidStart, NID_STEP, t) : ""}
              <span style={{ opacity: Math.floor(t * 2) % 2 ? 1 : 0 }}>_</span>
            </div>
          </>
        )}
      </div>
    );
    soft = ["Send", "Back"];
  } else if (t < T.result) {
    body = (
      <div style={{ fontSize: 24, marginTop: 50, textAlign: "center" }}>
        Please wait
        <Dots t={t} />
      </div>
    );
    soft = ["", ""];
  } else {
    body = (
      <div style={{ fontSize: 19.5, lineHeight: 1.22 }}>
        {RESULT.map((r, i) => (
          <div key={i} style={{ whiteSpace: "normal", marginBottom: 6 }}>
            {r}
          </div>
        ))}
      </div>
    );
    soft = ["OK", ""];
  }
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        padding: "10px 14px 6px",
        fontFamily: lcdFont,
        color: "#22301a",
        display: "flex",
        flexDirection: "column",
      }}
    >
      {/* status row: signal bars and battery */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", height: 18 }}>
        <div style={{ display: "flex", gap: 2, alignItems: "flex-end" }}>
          {[5, 8, 11, 14].map((h) => (
            <div key={h} style={{ width: 4, height: h, background: "#22301a" }} />
          ))}
        </div>
        <div style={{ width: 26, height: 12, border: "2px solid #22301a", padding: 1 }}>
          <div style={{ width: "100%", height: "100%", background: "#22301a" }} />
        </div>
      </div>
      <div style={{ flex: 1, marginTop: 6 }}>{body}</div>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 22 }}>
        <span>{soft[0]}</span>
        <span>{soft[1]}</span>
      </div>
    </div>
  );
};

/* ---------------- The phone (generic button phone, no brand) ---------------- */

const KEYS: [string, string][] = [
  ["1", "∞"], ["2", "abc"], ["3", "def"],
  ["4", "ghi"], ["5", "jkl"], ["6", "mno"],
  ["7", "pqrs"], ["8", "tuv"], ["9", "wxyz"],
  ["*", "+"], ["0", "␣"], ["#", "⇧"],
];

const pressAmount = (key: string, t: number) => {
  let m = 0;
  for (const p of PRESSES) {
    if (p.key !== key) continue;
    const d = t - p.at;
    if (d >= 0 && d < 0.26) m = Math.max(m, Math.sin((d / 0.26) * Math.PI));
  }
  return m;
};

const Key: React.FC<{ id: string; t: number; style: React.CSSProperties; children: React.ReactNode; tint?: string }> = ({
  id,
  t,
  style,
  children,
  tint = "#d9dde2",
}) => {
  const p = pressAmount(id, t);
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: `linear-gradient(180deg, ${tint} 0%, #9aa3ad 100%)`,
        boxShadow: `0 ${3 - p * 2}px 0 #3b4550, inset 0 1px 0 rgba(255,255,255,0.7), 0 0 ${p * 26}px rgba(120,255,170,${p * 0.85})`,
        transform: `translateY(${p * 2}px) scale(${1 - p * 0.05})`,
        filter: `brightness(${1 + p * 0.25})`,
        color: "#1d2733",
        fontFamily: SANS,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

const FeaturePhone: React.FC<{ t: number }> = ({ t }) => {
  const W = 330;
  return (
    <div
      style={{
        width: W,
        height: 760,
        borderRadius: "150px 150px 120px 120px / 120px 120px 160px 160px",
        background: "linear-gradient(160deg, #3b4c66 0%, #1d2638 55%, #141a27 100%)",
        boxShadow: "inset 0 2px 0 rgba(255,255,255,0.18), inset 0 -8px 20px rgba(0,0,0,0.5), 0 60px 120px rgba(0,0,0,0.6)",
        position: "relative",
        padding: "48px 26px 0",
        boxSizing: "border-box",
      }}
    >
      {/* earpiece */}
      <div style={{ margin: "0 auto", width: 70, display: "flex", flexDirection: "column", gap: 5, alignItems: "center" }}>
        {[46, 58, 46].map((w, i) => (
          <div key={i} style={{ width: w, height: 5, borderRadius: 3, background: "#0b0f18" }} />
        ))}
      </div>
      {/* fascia + screen */}
      <div
        style={{
          marginTop: 22,
          borderRadius: "44px 44px 70px 70px",
          background: "linear-gradient(180deg, #c9cbc4 0%, #a9aca3 100%)",
          padding: "18px 22px 26px",
          boxShadow: "inset 0 2px 6px rgba(0,0,0,0.35)",
        }}
      >
        <div
          style={{
            position: "relative",
            height: 228,
            borderRadius: 10,
            background: "radial-gradient(ellipse at 50% 40%, #b9d1a3 0%, #9fbb8a 70%, #8eab7a 100%)",
            boxShadow: "inset 0 3px 10px rgba(0,0,0,0.45)",
            overflow: "hidden",
          }}
        >
          <Lcd t={t} />
          {/* pixel grid */}
          <div
            style={{
              position: "absolute",
              inset: 0,
              backgroundImage:
                "linear-gradient(rgba(0,0,0,0.05) 1px, transparent 1px), linear-gradient(90deg, rgba(0,0,0,0.05) 1px, transparent 1px)",
              backgroundSize: "3px 3px",
            }}
          />
        </div>
      </div>
      {/* soft keys, nav, call and end */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: 16, padding: "0 6px" }}>
        <Key id="lsoft" t={t} style={{ width: 64, height: 30, borderRadius: "18px 8px 8px 18px" }}>
          <span style={{ fontSize: 14 }}>—</span>
        </Key>
        <Key id="nav" t={t} style={{ width: 86, height: 26, borderRadius: 14 }} tint="#bfe3f0">
          <span />
        </Key>
        <Key id="rsoft" t={t} style={{ width: 64, height: 30, borderRadius: "8px 18px 18px 8px" }}>
          <span style={{ fontSize: 14 }}>—</span>
        </Key>
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 12, padding: "0 10px" }}>
        <Key id="call" t={t} style={{ width: 66, height: 28, borderRadius: 14 }} tint="#9be3a9">
          <span style={{ fontSize: 16 }}>✆</span>
        </Key>
        <Key id="end" t={t} style={{ width: 66, height: 28, borderRadius: 14 }} tint="#f0a3a3">
          <span style={{ fontSize: 16 }}>✕</span>
        </Key>
      </div>
      {/* keypad */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "12px 16px", marginTop: 16, padding: "0 6px" }}>
        {KEYS.map(([k, sub]) => (
          <Key key={k} id={k} t={t} style={{ height: 38, borderRadius: "50%" }}>
            <span style={{ fontSize: 19, fontWeight: 700 }}>{k}</span>
            <span style={{ fontSize: 10, marginLeft: 4, opacity: 0.7 }}>{sub}</span>
          </Key>
        ))}
      </div>
    </div>
  );
};

/* ---------------- Film ---------------- */

const CUE = { they: 2.6, remember: 5.2, forget: 7.4, dial: 9.6, menu: 14.4, nid: 18.0, result: 21.6, end: 25.2 };
export const USSD_TOTAL = s(28.8);

const Caption: React.FC<{ from: number; to: number; children: React.ReactNode; color?: string; size?: number }> = ({
  from,
  to,
  children,
  color,
  size = 64,
}) => (
  <Sequence from={s(from)} durationInFrames={s(to) - s(from)} layout="none">
    <Title dur={s(to) - s(from)} size={size} weight={700} align="left" color={color}>
      {children}
    </Title>
  </Sequence>
);

/* Voice-over: owner's second recording (public/vo-ussd2.wav, normalised to -16 LUFS). Its eleven phrases, found by
   silence detection, are placed at the shot cues in script order: [start in recording, end in recording, place at film second]. */
const VO_SEGS: [number, number, number][] = [
  [0.0, 2.35, 0.3], // But most people don't have the app.
  [2.68, 3.51, 2.8], // They use these.
  [3.8, 4.8, 5.4], // Remember these?
  [5.18, 6.17, 7.6], // We didn't forget.
  [6.6, 7.8, 10.0], // Dial one short code.
  [8.08, 9.6, 11.4], // No app. No internet.
  [9.89, 11.31, 14.6], // Pick from a simple menu…
  [11.59, 12.85, 18.2], // enter your National ID…
  [13.12, 14.55, 21.8], // and see your benefit status.
  [14.9, 15.8, 25.4], // Nagorik Shathi.
  [16.08, 17.71, 26.55], // Smartphone or not.
];
const ussdMusicVolume = (f: number) => {
  const t = f / FPS;
  let d = Infinity;
  for (const [a, b, at] of VO_SEGS) {
    const st = at, en = at + (b - a);
    d = Math.min(d, t < st ? st - t : t > en ? t - en : 0);
  }
  const k = interpolate(d, [0.15, 0.6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return 0.55 + (1.0 - 0.55) * k;
};

export const UssdFilm: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;

  // phone: rises centre-stage, then glides to the left third for the walkthrough
  const rise = ramp(frame, s(CUE.they), s(CUE.they) + s(1.6), 1, 0);
  const glide = ramp(frame, s(CUE.dial) - s(0.4), s(CUE.dial) + s(1.2), 0, 1, EASE_IO);
  const push = ramp(frame, s(CUE.menu), s(CUE.end), 0, 1, Easing.linear);
  const phoneOut = ramp(frame, s(CUE.end) - 10, s(CUE.end), 1, 0, EASE_IO);
  const phoneX = interpolate(glide, [0, 1], [0, -440]);
  const phoneY = 130 + rise * 800 + glide * 115;
  const phoneScale = (1.0 + glide * 0.5) * (1 + push * 0.05);
  const ry = interpolate(glide, [0, 1], [-10, 14]) - push * 4;

  const endA = ramp(frame, s(CUE.end), s(CUE.end) + 24, 0, 1);

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Audio src={staticFile("music-ussd.wav")} volume={ussdMusicVolume} />
      {VO_SEGS.map(([a, b, at], i) => (
        <Sequence key={i} from={Math.round(at * FPS)} durationInFrames={Math.round((b - a + 0.2) * FPS)} layout="none">
          <Audio
            src={staticFile("vo-ussd2.wav")}
            trimBefore={Math.max(0, Math.round((a - 0.08) * FPS))}
            trimAfter={Math.round((b + 0.12) * FPS)}
          />
        </Sequence>
      ))}

      {/* opening lines, centred */}
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 150 }}>
        <Sequence durationInFrames={s(CUE.they)} layout="none">
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
            <Title dur={s(CUE.they)} size={76} weight={700}>
              But most people don’t have the app.
            </Title>
          </AbsoluteFill>
        </Sequence>
        <Sequence from={s(CUE.they)} durationInFrames={s(CUE.remember - CUE.they)} layout="none">
          <Title dur={s(CUE.remember - CUE.they)} size={76} weight={700}>
            They use these.
          </Title>
        </Sequence>
        <Sequence from={s(CUE.remember)} durationInFrames={s(CUE.forget - CUE.remember)} layout="none">
          <Title dur={s(CUE.forget - CUE.remember)} size={76} weight={700}>
            Remember these?
          </Title>
        </Sequence>
        <Sequence from={s(CUE.forget)} durationInFrames={s(CUE.dial - CUE.forget)} layout="none">
          <Title dur={s(CUE.dial - CUE.forget)} size={76} weight={700} color="#30D158">
            We didn’t forget.
          </Title>
        </Sequence>
      </AbsoluteFill>

      {/* the phone */}
      {frame >= s(CUE.they) && frame < s(CUE.end) && (
        <AbsoluteFill style={{ opacity: phoneOut }}>
          <Glow x={`${50 - glide * 20}%`} y="58%" color="48,170,110" o={(1 - rise) * 0.9} />
          <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", perspective: 2400 }}>
            <div
              style={{
                transform: `translate(${phoneX}px, ${phoneY}px) scale(${phoneScale}) rotateY(${ry}deg) rotateX(${6 - glide * 2}deg)`,
              }}
            >
              <FeaturePhone t={t} />
            </div>
          </AbsoluteFill>
        </AbsoluteFill>
      )}

      {/* walkthrough captions, right two-thirds */}
      <AbsoluteFill style={{ justifyContent: "center", paddingLeft: 1010, paddingRight: 120 }}>
        <Caption from={CUE.dial + 0.6} to={CUE.menu}>
          Dial one short code.
        </Caption>
        <Caption from={CUE.menu} to={CUE.nid}>
          No internet needed.
        </Caption>
        <Caption from={CUE.nid} to={CUE.result}>
          Just your National ID.
        </Caption>
        <Caption from={CUE.result} to={CUE.end}>
          <>
            Your benefit status.
            <br />
            <span style={{ color: "#30D158" }}>On any phone.</span>
          </>
        </Caption>
      </AbsoluteFill>

      {/* end card, matching the app film */}
      {frame >= s(CUE.end) && (
        <AbsoluteFill style={{ background: "#F5F5F7", justifyContent: "center", alignItems: "center", opacity: ramp(frame, s(CUE.end), s(CUE.end) + 10, 0, 1) }}>
          <div style={{ opacity: endA, transform: `scale(${0.96 + endA * 0.04})`, filter: `blur(${(1 - endA) * 8}px)`, display: "flex", flexDirection: "column", alignItems: "center" }}>
            <AppIcon size={200} light />
            <div style={{ fontFamily: SANS, fontSize: 96, fontWeight: 700, letterSpacing: "-0.02em", color: "#0B3C5D", marginTop: 40 }}>
              Nagorik Shathi
            </div>
          </div>
          <Sequence from={s(CUE.end) + 16} layout="none">
            <Title dur={s(10)} size={40} weight={500} color="#3A3A3C" style={{ marginTop: 22 }}>
              Smartphone or not.
            </Title>
          </Sequence>
          <Sequence from={s(CUE.end) + 26} layout="none">
            <Title dur={s(10)} size={24} weight={500} color="#86868B" style={{ marginTop: 30 }}>
              Simulated USSD session · short code shown is a placeholder
            </Title>
          </Sequence>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export { EASE };
