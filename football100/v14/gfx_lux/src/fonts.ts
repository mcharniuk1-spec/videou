import {cancelRender, continueRender, delayRender, staticFile} from 'remotion';

type Spec = {family: string; file: string; weight: string};
export const FONT_SPECS: Spec[] = [
  {family: 'ImpactLocal', file: 'fonts/Impact.ttf', weight: '400'}, // subtitles only
  {family: 'Poppins', file: 'fonts/Poppins-Regular.ttf', weight: '400'},
  {family: 'Poppins', file: 'fonts/Poppins-Medium.ttf', weight: '500'},
  {family: 'Poppins', file: 'fonts/Poppins-SemiBold.ttf', weight: '600'},
  {family: 'Poppins', file: 'fonts/Poppins-Bold.ttf', weight: '700'},
  {family: 'Poppins', file: 'fonts/Anton-Regular.ttf', weight: '800'}, // v14 LUX: every 800 'display' face is Anton (hero, hook, quiz question, big numbers)
];

let started: Promise<void> | null = null;
export type FontReport = {ok: boolean; faces: {family: string; weight: string; status: string}[]; checks: Record<string, boolean>};
let report: FontReport = {ok: false, faces: [], checks: {}};
export const fontReport = () => report;

/** Loads every face once via explicit FontFace objects; holds the render (delayRender) until all are ready. */
export function loadFonts(): Promise<void> {
  if (started) return started;
  const handle = delayRender('Loading DOT fonts', {timeoutInMilliseconds: 60000});
  const faces: FontFace[] = [];
  started = Promise.all(
    FONT_SPECS.map(async (s) => {
      const ff = new FontFace(s.family, `url(${staticFile(s.file)})`, {weight: s.weight});
      await ff.load();
      (document.fonts as any).add(ff);
      faces.push(ff);
    }),
  )
    .then(() => document.fonts.ready)
    .then(() => {
      const checks: Record<string, boolean> = {};
      for (const s of FONT_SPECS) checks[`${s.weight} 40px ${s.family}`] = document.fonts.check(`${s.weight} 40px ${s.family}`);
      report = {ok: faces.length === FONT_SPECS.length && Object.values(checks).every(Boolean), faces: faces.map((f) => ({family: f.family, weight: String(f.weight), status: f.status})), checks};
      if (!report.ok) {
        console.error('DOT font check FAILED', JSON.stringify(report));
        cancelRender(new Error('DOT fonts missing or failed to load (would render fallback fonts): ' + JSON.stringify(report)));
        return;
      }
      continueRender(handle);
    })
    .catch((e) => {
      console.error('DOT font load failed', e);
      cancelRender(new Error('DOT font load failed: ' + String(e)));
    });
  return started;
}
