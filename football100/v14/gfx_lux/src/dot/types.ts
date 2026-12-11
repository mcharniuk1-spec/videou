import type {Caption, Club, Status, SubjectTrack} from '../types';

export type Anchor = {x: number; y: number} | {track: string};
export type Theme = 'ink' | 'paper';
export type TransitionKind = 'dot_wipe' | 'hourglass' | 'halftone' | 'streak' | 'card' | 'whip' | 'iris';
export type DotMode = 'period' | 'ampersand' | 'none' | `letter:${number}`;

export type LegacyType =
  | 'scorebug'
  | 'goal_banner'
  | 'player_tag'
  | 'stat_row'
  | 'prob_bars'
  | 'rumour_card'
  | 'transfer_card'
  | 'rating_badge'
  | 'lower_third'
  | 'hook_title'
  | 'source_card'
  | 'end_card';
export type NewType = 'transition' | 'hero_word' | 'interlude' | 'frame_furniture' | 'ball_marker' | 'quiz_card' | 'spotlight' | 'odometer' | 'blur_type' | 'word_slam' | 'zoom_punch';
export type DotItemType = LegacyType | NewType;

type Base<T extends DotItemType, P> = {type: T; t: number; len: number; props: P};

// ---------- legacy item props (same fields as v13/gfx/PROPS.md, re-skinned) ----------
export type ScorebugProps = {home: Club; away: Club; score: [number, number]; scoreFrom?: [number, number]; clock?: string; clockFrom?: number; comp?: string; y?: number};
export type GoalBannerProps = {scorer: string; minute?: string; assist?: string; home?: Club; away?: Club; score?: [number, number]; label?: string; y?: number};
export type PlayerTagProps = {track: string; name: string; number?: number | string; pos?: string; rating?: {value: string; source: string}; lift?: number};
export type StatRowProps = {items: {value: number | string; label: string; prefix?: string; suffix?: string; decimals?: number}[]; title?: string; source?: string; y?: number};
export type ProbBarsProps = {variant?: 'hero' | 'card'; rows: {label: string; value: number; display?: string; sub?: string; color?: string}[]; source: string; date: string; title?: string; disclaimer?: string | false; y?: number};
export type TransferProps = {status: Status; player: string; from?: Club; to?: Club; fee?: string; feeLabel?: string; headline?: string; source: string; date?: string; kicker?: string; y?: number};
export type RatingBadgeProps = {value: string; source: string; date?: string; label?: string; x?: number; y?: number};
export type LowerThirdProps = {name: string; role?: string; y?: number};
export type HookTitleProps = {lines?: string[]; text?: string; kicker?: string; hero?: string; sub?: string; hi?: number[]; y?: number; status?: string; source?: string; date?: string; avoid?: AvoidBox; scrim?: number};
export type SourceCardProps = {author: string; text: string; handle?: string; date?: string; label?: string; y?: number};
export type EndCardProps = {title?: string; sub?: string; sub2?: string; url?: string; echo?: boolean; /** s, default 0.45: the card is fully transparent on the last frame */ fade_out_s?: number};

// ---------- new item props ----------
export type TransitionProps = {
  kind: TransitionKind;
  anchor?: Anchor; // origin of dot_wipe / halftone; default frame centre {x:540,y:960}
  anchor_out?: Anchor; // dot_wipe: where the dot shrinks to in the NEW shot (default = anchor)
  theme?: Theme; // colour of the cover (default "ink")
  mode?: 'cover' | 'window'; // default "cover"
  hold?: number; // cover: seconds of TOTAL cover around the cut (default 0.1, range 0.067-0.2). window: ignored
  seed?: number; // particle / streak randomness (default 1)
  label?: string; // streak: text smeared across (optional)
  grid?: number; // halftone grid px (default 36)
  fill?: 'dot' | 'theme'; // dot_wipe: disc colour. "dot" (default) = solid #FF5620 giant circle (ref B_16s0); "theme" = ink/paper disc with a dot-colour ring
  stay?: number; // dot_wipe: seconds the 26 px dot stays after the shrink (default 0.3)
  covers_cut?: boolean; // streak: slabs close to TOTAL cover on the contract frames (default true). false = label on a hard cut (no cover)
  end?: 'open' | 'cover'; // hourglass window: "cover" (default) pinches to total ink at t_reveal (under the reveal card), "open" reopens onto the footage
  /** injected by DotOverlay (never written by builders): absolute t_reveal of the quiz this think window belongs to */
  __reveal?: number;
};
/** px box (frame coordinates) of the subject's face/head that a hero block must not cover (builder: from subject_tracks head box). */
export type AvoidBox = {x: number; y: number; w: number; h: number};
export type HeroWordProps = {kicker?: string; hero: string; sub?: string; dot?: DotMode; pos?: 'upper' | 'center'; accent_word?: string; theme?: Theme; trigger_word?: string; count?: boolean | number; echoes?: number; scrim?: number; avoid?: AvoidBox};
export type InterludeProps = {enter?: 'wipe' | 'cut'; theme?: Theme; kicker?: string; hero: string; sub?: string; dot?: DotMode; rule?: boolean; accent_word?: string; trigger_word?: string; count?: boolean | number; echoes?: number};
export type FrameFurnitureProps = {header_left?: string; header_right?: string; beats?: number; beat_times?: number[]; chapter_names?: string[]; scrim?: boolean};
export type BallMarkerProps = {track: string; label: string; sublabel?: string; status?: Status};
export type QuizOption = {key: 'A' | 'B' | 'C'; text: string};
export type QuizCardProps = {
  question: string;
  question_short: string;
  options: QuizOption[];
  correct: 'A' | 'B' | 'C';
  answer_text: string;
  answer_source: string;
  t_opt: [number, number, number]; // seconds after item.t when rows A/B/C appear (trigger words)
  t_pill: number; // seconds after item.t when the big card shrinks to the pill
  t_think: number; // seconds after item.t when the think phase starts
  t_reveal: number; // seconds after item.t when the answer is revealed
  think_s?: number; // default 2.5
  reveal_large_s?: number; // seconds the reveal veil stays up (subtitles hidden) default 2.0, min 1.5; then a 0.4 s fade-out
  answer_sub?: string; // optional line under the answer on the reveal veil ("58.8 %", "39 games"); answer_source then moves to a micro line below it
};

export type DotItem =
  | Base<'scorebug', ScorebugProps>
  | Base<'goal_banner', GoalBannerProps>
  | Base<'player_tag', PlayerTagProps>
  | Base<'stat_row', StatRowProps>
  | Base<'prob_bars', ProbBarsProps>
  | Base<'rumour_card', TransferProps>
  | Base<'transfer_card', TransferProps>
  | Base<'rating_badge', RatingBadgeProps>
  | Base<'lower_third', LowerThirdProps>
  | Base<'hook_title', HookTitleProps>
  | Base<'source_card', SourceCardProps>
  | Base<'end_card', EndCardProps>
  | Base<'transition', TransitionProps>
  | Base<'hero_word', HeroWordProps>
  | Base<'interlude', InterludeProps>
  | Base<'frame_furniture', FrameFurnitureProps>
  | Base<'ball_marker', BallMarkerProps>
  | Base<'quiz_card', QuizCardProps>
  | Base<'spotlight', any>
  | Base<'odometer', any>
  | Base<'blur_type', any>
  | Base<'word_slam', any>
  | Base<'zoom_punch', any>;

export type DotOverlayProps = {
  fps: number;
  duration: number;
  style?: 'dot';
  header?: {left?: string; right?: string};
  beat_times?: number[];
  hide_subtitle_ranges?: [number, number][];
  /** subtitle highlight words (`captions[].hi`): "yellow" (default, owner rule v13 #1, #FFE14D) or "white" (no highlight colour) */
  subtitle_hi?: 'yellow' | 'white';
  captions: Caption[];
  items: DotItem[];
  subject_tracks: SubjectTrack[];
};

/** Props every DOT component receives. `frame` is the GLOBAL frame number of the composition. */
export type ItemProps<T extends DotItem = DotItem> = {
  item: T;
  frame: number;
  fps: number;
  tracks: SubjectTrack[];
  /** per-frame context computed by DotOverlay (furniture only): interlude opacity per theme, header dim while a hero card is up */
  ctx?: FrameCtx;
};
export type FrameCtx = {mix: {ink: number; paper: number}; heroDim: number; part?: 'scrim' | 'text'};
export type ItemOf<K extends DotItemType> = Extract<DotItem, {type: K}>;
