// HUD lane (B1): DOT re-skin of the legacy HUD + BallMarker + QuizCard. Props are IDENTICAL to v13/gfx/PROPS.md.
// Files: kit.tsx (panel, kicker, helpers) StatusPill.tsx Scoreboard.tsx (Scorebug, GoalBanner) Cards.tsx (StatRow, ProbBars,
// RumourCard, TransferCard, RatingBadge) Marker.tsx (BallMarker, PlayerTag) Quiz.tsx (QuizCard).
export {Scorebug, GoalBanner} from './Scoreboard';
export {StatRow, ProbBars, RumourCard, TransferCard, RatingBadge} from './Cards';
export {BallMarker, PlayerTag, MARKER_MIN_Y} from './Marker';
export {QuizCard, QuizTop} from './Quiz';
/** StatusPill: CONFIRMED/OFFICIAL green, REPORTED amber, RUMOUR/MARKET red (dot) outline. */
export {StatusPill, PILL_COLOR, statusPillWidth} from './StatusPill';
