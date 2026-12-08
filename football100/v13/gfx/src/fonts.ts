import {continueRender, delayRender, staticFile} from 'remotion';

type Spec = {family: string; file: string; weight?: string};
const SPECS: Spec[] = [
  {family: 'ImpactLocal', file: 'fonts/Impact.ttf'},
  {family: 'Anton', file: 'fonts/Anton-Regular.ttf'},
  {family: 'Barlow Condensed', file: 'fonts/BarlowCondensed-Medium.ttf', weight: '500'},
  {family: 'Barlow Condensed', file: 'fonts/BarlowCondensed-SemiBold.ttf', weight: '600'},
  {family: 'Barlow Condensed', file: 'fonts/BarlowCondensed-Bold.ttf', weight: '700'},
  {family: 'Inter', file: 'fonts/Inter-Variable.ttf', weight: '100 900'},
];

let started: Promise<void> | null = null;

/** Loads all fonts once; holds the render until every face is ready. */
export function loadFonts(): Promise<void> {
  if (started) return started;
  const handle = delayRender('Loading HUD fonts', {timeoutInMilliseconds: 60000});
  started = Promise.all(
    SPECS.map(async (s) => {
      const ff = new FontFace(s.family, `url(${staticFile(s.file)})`, {weight: s.weight ?? '400'});
      await ff.load();
      (document.fonts as any).add(ff);
    }),
  )
    .then(() => document.fonts.ready)
    .then(() => {
      continueRender(handle);
    })
    .catch((e) => {
      console.error('font load failed', e);
      continueRender(handle);
    });
  return started;
}
