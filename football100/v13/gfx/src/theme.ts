import type {CSSProperties} from 'react';

export const C = {
  bg: '#0B0C0F',
  charcoal: '#15171C',
  ivory: '#F4EFE6',
  gold: '#C9A24B',
  green: '#2ECC71',
  amber: '#FFAA1E',
  red: '#EB4034',
  paleYellow: '#FFE14D',
  panel: 'rgba(15,16,20,0.86)',
  hair: 'rgba(244,239,230,0.16)',
  ivory70: 'rgba(244,239,230,0.72)',
  ivory55: 'rgba(244,239,230,0.55)',
};

export const F = {
  impact: "'ImpactLocal', Impact, 'Anton', sans-serif",
  display: "'Anton', 'ImpactLocal', Impact, sans-serif",
  label: "'Barlow Condensed', 'Arial Narrow', sans-serif",
  body: "'Inter', 'Helvetica Neue', Arial, sans-serif",
};

export const W = 1080;
export const H = 1920;
export const SAFE = {x0: 48, x1: 1032, y0: 140, y1: 1500};
/** Keep x>960 clear of key content when y>1000 (Shorts buttons). */
export const RIGHT_FREE_X = 960;
export const RIGHT_FREE_Y = 1000;

export const panelStyle: CSSProperties = {
  background: C.panel,
  borderRadius: 24,
  border: '1px solid rgba(244,239,230,0.10)',
  boxShadow: '0 16px 44px rgba(0,0,0,0.38), 0 2px 6px rgba(0,0,0,0.30)',
};

export const STATUS_COLOR: Record<string, string> = {
  CONFIRMED: C.green,
  OFFICIAL: C.green,
  REPORTED: C.amber,
  RUMOUR: C.red,
  MARKET: C.amber,
};
