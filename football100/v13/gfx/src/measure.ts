let ctx: CanvasRenderingContext2D | null = null;

/** Width in px of `text` at the given CSS font shorthand (fonts must be loaded). */
export function textWidth(text: string, font: string, letterSpacing = 0): number {
  if (!ctx) ctx = document.createElement('canvas').getContext('2d');
  if (!ctx) return text.length * 20;
  ctx.font = font;
  return ctx.measureText(text).width + letterSpacing * text.length;
}

/** Largest font size <= maxSize (>= minSize) such that text fits maxW. */
export function fitSize(
  text: string,
  family: string,
  weight: string | number,
  maxSize: number,
  maxW: number,
  letterSpacingEm = 0,
  minSize = 18,
): number {
  const w = textWidth(text, `${weight} ${maxSize}px ${family}`, letterSpacingEm * maxSize);
  if (w <= maxW) return maxSize;
  return Math.max(minSize, Math.floor((maxSize * maxW) / w));
}
