import React from "react";
import { Composition } from "remotion";
import { FPS, LaunchFilm, TOTAL } from "./Composition";
import { UssdFilm, USSD_TOTAL } from "./Ussd";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="LaunchFilm" component={LaunchFilm} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} />
    <Composition id="UssdFilm" component={UssdFilm} durationInFrames={USSD_TOTAL} fps={FPS} width={1920} height={1080} />
  </>
);
