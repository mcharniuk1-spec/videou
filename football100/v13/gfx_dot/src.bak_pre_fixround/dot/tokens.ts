// DOT style tokens (DOT_STYLE.md section 2) + safe zones + layout zones. Pure data, no imports.

export const C = {
  dot: '#FF5620',
  ink: '#070707',
  paper: '#EDEDED',
  paperEdge: '#D9D9D8',
  ivory: '#F4F1EA',
  muteDark: '#8E8E8E', // kickers / micro-labels on dark
  muteLight: '#6B6B6B', // on light
  green: '#2ECC71',
  amber: '#FFAA1E',
  /**
   * Subtitles only: the ONE documented non-palette colour. Pale yellow on a number/name = owner rule v13 #1 (BRIEF.md line 6, PLAYBOOK.md).
   * Never used in DOT cards. gfx.json `subtitle_hi:"white"` switches it off (highlight = plain white).
   */
  subHi: '#FFE14D',
  // derived
  inkPanel: 'rgba(7,7,7,0.86)',
  ivory40: 'rgba(244,241,234,0.40)',
  ivory70: 'rgba(244,241,234,0.70)',
  hairDark: 'rgba(244,241,234,0.12)',
  hairLight: 'rgba(7,7,7,0.14)',
} as const;

/**
 * Status pills (ONE map for HookTitle and hud/StatusPill, DOT_STYLE section 2): CONFIRMED/OFFICIAL green, REPORTED amber (the only amber),
 * RUMOUR and MARKET = the dot colour. Do not add a second map.
 */
export const STATUS_COLOR: Record<string, string> = {
  CONFIRMED: C.green,
  OFFICIAL: C.green,
  REPORTED: C.amber,
  MARKET: C.dot,
  RUMOUR: C.dot,
};

export const F = {
  poppins: "'Poppins', 'Helvetica Neue', Arial, sans-serif",
  /** Subtitles ONLY. */
  impact: "'ImpactLocal', Impact, 'Arial Black', sans-serif",
} as const;

export const WT = {regular: 400, medium: 500, semibold: 600, bold: 700, extrabold: 800} as const;

export const W = 1080;
export const H = 1920;

export const SAFE = {x0: 48, x1: 1032, y0: 140, y1: 1500} as const;
/** keep x > RIGHT_FREE_X empty of key content when y > RIGHT_FREE_Y (Shorts buttons). */
export const RIGHT_FREE_X = 960;
export const RIGHT_FREE_Y = 1000;

export const ZONES = {
  marginX: 72,
  headerY: 160, // centre line of header micro-labels (y 150-190 box)
  footerY: 1460, // centre line of chapter counter (left)
  subBand: {y0: 1160, y1: 1420}, // Impact subtitles
  heroUpper: {y0: 300, y1: 700}, // hero_word pos "upper" (left aligned x=72)
  heroCenterY: 720, // hero_word pos "center": block centred on x=540, y=720
  cardBottomMax: 1140, // cards must end above the subtitle band
  quizChipsY: 1300, // think phase: chips A B C centre line
  pill: {x: 72, y: 206, h: 64, maxW: 648}, // quiz pill during the story (below the header)
} as const;

export const MICRO = {size: 22, tracking: 0.18, opacity: 0.7} as const; // header / counter micro-labels
export const GRID = 36; // halftone grid (px)
export const BEATS = 8;
