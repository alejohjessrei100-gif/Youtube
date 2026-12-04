import React from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Timeline} from './types';
import {Shot} from './Shot';

// Caption font ships with the engine (public/fonts), so renders never depend on Google Fonts being reachable.
// latin + latin-ext (Polish and other accented names: Ł, ó, ś ...).
const fontFamily = 'Nunito';
const LATIN_EXT = 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF';
if (typeof document !== 'undefined') {
  const handle = delayRender('Loading Nunito font');
  const faces = [
    new FontFace(fontFamily, `url(${staticFile('fonts/nunito-900.woff2')}) format('woff2')`, {weight: '900'}),
    new FontFace(fontFamily, `url(${staticFile('fonts/nunito-900-latin-ext.woff2')}) format('woff2')`, {weight: '900', unicodeRange: LATIN_EXT}),
  ];
  Promise.all(faces.map((f) => f.load()))
    .then((loaded) => { loaded.forEach((f) => document.fonts.add(f)); continueRender(handle); })
    .catch((e) => { console.error('font load failed', e); continueRender(handle); });
}

// One word at a time, instant swap, MASTER_BLUEPRINT §6.4.
const Captions: React.FC<{tl: Timeline}> = ({tl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const c = tl.captions.find((x) => t >= x.start - 1e-6 && t < x.end - 1e-6);
  if (!c) return null;
  const size = 88;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 0, right: 0, top: 1025 - size * 0.76, textAlign: 'center', whiteSpace: 'nowrap',
        fontFamily, fontWeight: 900, fontSize: size, lineHeight: 1, color: '#FFFFFF',
        WebkitTextStroke: '14px #000', paintOrder: 'stroke fill', textShadow: '5px 5px 6px rgba(0,0,0,0.85)'}}>
        {c.text}
      </div>
    </AbsoluteFill>
  );
};

export const Video: React.FC<{tl: Timeline}> = ({tl}) => {
  const {fps} = useVideoConfig();
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {tl.shots.map((s, i) => {
        const from = Math.round(s.start * fps);
        const dur = Math.max(1, Math.round(s.end * fps) - from);
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur} layout="none">
            <Shot shot={s} next={tl.shots[i + 1]} tl={tl} />
          </Sequence>
        );
      })}
      <Captions tl={tl} />
      <Audio src={staticFile(`p/${tl.slug}/${tl.audio}`)} />
      {(tl.sfx ?? []).map((x, i) => {
        // SFX: sparse, literal, 5-12 dB under the voice, cut hard at its end with a 15 ms anti-click ramp
        const from = Math.round(x.t * fps);
        const n = Math.max(2, Math.round(x.dur * fps));
        const ramp = Math.max(1, Math.round(0.015 * fps));
        return (
          <Sequence key={`sfx${i}`} from={from} durationInFrames={n} layout="none">
            <Audio src={staticFile(`p/${tl.slug}/${x.src}`)}
              volume={(f) => x.vol * Math.min(1, (f + 1) / ramp, (n - f) / ramp)} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
