import React from "react";
import { Composition } from "remotion";
import { BrandPreview, TOTAL_FRAMES } from "./brand/BrandPreview";
import { FontGate } from "./brand/fonts";
import { BelgiumThumbnail } from "./news/BelgiumThumbnail";
import { NativeShort } from "./news/NativeShort";
import type { Story } from "./news/model";
import demo from "../stories/design-proof.json";
import { frame } from "./brand/tokens";
import { ShortTemplate } from "./shorts/ShortTemplate";
import { TariffShort, tariffPreview } from "./shorts/TariffShort";
import { TopicShort } from "./shorts/TopicShort";
import type { TopicShortProps } from "./shorts/topicTypes";
import { defaultShortProps, ShortProps } from "./shorts/types";

const FPS = frame.fps;
const gate=<P extends object,>(C:React.ComponentType<P>):React.FC<P> => (p)=><FontGate><C {...p}/></FontGate>;
const GBrand=gate(BrandPreview), GLegacy=gate(ShortTemplate), GTopic=gate(TopicShort), GTariff=gate(TariffShort);

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="BelgiumThumbnail" component={BelgiumThumbnail} durationInFrames={1} fps={FPS} width={frame.width} height={frame.height}/>
      <Composition id="NativeShort" component={NativeShort} defaultProps={demo as Story} durationInFrames={demo.durationSeconds*FPS} fps={FPS} width={frame.width} height={frame.height} calculateMetadata={({props})=>({durationInFrames:Math.round(props.durationSeconds*FPS)})}/>
      <Composition
        id="BrandPreview"
        component={GBrand}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={frame.width}
        height={frame.height}
      />
      <Composition
        id="LegacyShort"
        component={GLegacy}
        defaultProps={defaultShortProps}
        calculateMetadata={({ props }) => {
          const p = props as ShortProps;
          const seconds = Math.min(60, Math.max(15, p.durationSeconds));
          return { durationInFrames: Math.round(seconds * FPS) };
        }}
        durationInFrames={defaultShortProps.durationSeconds * FPS}
        fps={FPS}
        width={frame.width}
        height={frame.height}
      />
      <Composition
        id="Short"
        component={GTopic}
        defaultProps={tariffPreview}
        calculateMetadata={({ props }) => {
          const p = props as TopicShortProps;
          return { durationInFrames: Math.round(p.durationSeconds * FPS) };
        }}
        durationInFrames={tariffPreview.durationSeconds * FPS}
        fps={FPS}
        width={frame.width}
        height={frame.height}
      />
      <Composition
        id="TariffBaseline"
        component={GTopic}
        defaultProps={{...tariffPreview, heroVersion: "original"} as TopicShortProps}
        durationInFrames={24 * FPS}
        fps={FPS}
        width={frame.width}
        height={frame.height}
      />
      <Composition
        id="TariffShort"
        component={GTariff}
        durationInFrames={24 * FPS}
        fps={FPS}
        width={frame.width}
        height={frame.height}
      />
    </>
  );
};
