import React, {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

/**
 * Loads the local OFL webfonts (Inter, Inter Tight, JetBrains Mono, Poppins)
 * before any frame is captured, using the FontFace API and Remotion's
 * delayRender API. The FontFace route waits for each file to be decoded, so the
 * text never renders with a missing fallback font on minimal Linux machines.
 */
const FONTS: {family: string; weight: string; file: string}[] = [
  {family: 'Inter', weight: '500', file: 'inter-500-normal.woff2'},
  {family: 'Inter', weight: '600', file: 'inter-600-normal.woff2'},
  {family: 'Inter', weight: '700', file: 'inter-700-normal.woff2'},
  {family: 'Inter Tight', weight: '700', file: 'inter-tight-latin-700-normal.woff2'},
  {family: 'Inter Tight', weight: '800', file: 'inter-tight-latin-800-normal.woff2'},
  {family: 'JetBrains Mono', weight: '500', file: 'jetbrains-mono-latin-500-normal.woff2'},
  {family: 'Poppins', weight: '500', file: 'poppins-latin-500-normal.woff2'},
  {family: 'Poppins', weight: '600', file: 'poppins-latin-600-normal.woff2'},
];

export const Fonts: React.FC = () => {
  const [handle] = useState(() => delayRender('Loading local OFL fonts'));

  useEffect(() => {
    let done = false;
    const finish = () => {
      if (!done) {
        done = true;
        continueRender(handle);
      }
    };
    Promise.all(
      FONTS.map((f) => {
        const face = new FontFace(f.family, `url(${staticFile(`fonts/${f.file}`)}) format('woff2')`, {
          weight: f.weight,
          style: 'normal',
        });
        return face
          .load()
          .then((loaded) => {
            document.fonts.add(loaded);
          })
          .catch((err) => {
            console.error('font load error', f.file, err);
          });
      })
    )
      .then(finish)
      .catch(finish);
    // Safety net: never block a render if a font fails to decode.
    const timer = setTimeout(finish, 15000);
    return () => clearTimeout(timer);
  }, [handle]);

  return null;
};
