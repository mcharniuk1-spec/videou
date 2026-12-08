// Base types shared by every layer. DOT item types live in ./dot/types.
export type Caption = {t0: number; t1: number; text: string; hi?: number[]};
export type TrackPt = {t: number; cx: number; cy: number; w: number; h: number};
export type SubjectTrack = {id: string; t0: number; t1: number; track: TrackPt[]};
export type Club = {code: string; color?: string};
export type Status = 'CONFIRMED' | 'OFFICIAL' | 'REPORTED' | 'RUMOUR' | 'MARKET';
export type {DotItem, DotItemType, DotOverlayProps, ItemProps} from './dot/types';
