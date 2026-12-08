export type Caption = {t0: number; t1: number; text: string; hi?: number[]};
export type TrackPt = {t: number; cx: number; cy: number; w: number; h: number};
export type SubjectTrack = {id: string; t0: number; t1: number; track: TrackPt[]};
export type ItemType =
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
export type Item = {type: ItemType; t: number; len: number; props?: Record<string, any>};
export type OverlayProps = {
  fps: number;
  duration: number;
  captions: Caption[];
  items: Item[];
  subject_tracks: SubjectTrack[];
};
export type Club = {code: string; color?: string};
export type Status = 'CONFIRMED' | 'OFFICIAL' | 'REPORTED' | 'RUMOUR' | 'MARKET';
