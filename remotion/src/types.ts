/** The interface every generated scene implements. */
export type SceneProps = {
  sceneId: string;
  startFrame: number;
  durationInFrames: number;
};

/** One row of planning/segments.json, as far as Remotion needs it. */
export type SceneMeta = {
  id: string;
  order: number;
  engine: 'remotion' | 'manim' | 'mixed';
  startFrame: number;
  durationInFrames: number;
  startTime: number;
  duration: number;
  coreIdea: string;
  transcript: string;
  card: {
    title: string;
    purpose: string;
    preview: {
      kicker: string;
      heading: string;
      body: string;
      items: string[];
      manim_description: string;
    };
  };
  manim: {
    enabled: boolean;
    region: 'full' | 'right' | 'left';
    widthPercent: number;
    assetPresent: boolean;
  };
  layout: {
    type: string;
    leftWidthPercent?: number;
    rightWidthPercent?: number;
  };
};
