import type { HTMLAttributes, SVGProps } from 'react';
import { BRAND_VIEWBOX, SpriteUse } from '../brand/Brand';
import { cn } from '@/lib/utils';

/**
 * Edelweiss — the brand's primary ornament motif (decorative, aria-hidden).
 *
 * <Edelweiss />       the logo's own flower (the one at the tip of the crescent): empty states, seals, hero art.
 * <EdelweissGlyph />  the same flower with bolder lines for small spots: divider centres, bullets, nav markers,
 *                     timeline dots (default h-4 w-4). Both use currentColor (default text-ornament).
 *                     The lace buttons keep the logo's own lines (public/ornaments/btn/edelweiss.svg).
 */
type Props = SVGProps<SVGSVGElement>;

export function Edelweiss({ className = 'h-8 w-8', ...rest }: Props) {
  return (
    <svg
      viewBox={BRAND_VIEWBOX.edelweiss.join(' ')}
      fill="currentColor"
      aria-hidden="true"
      focusable="false"
      className={cn('text-ornament', className)}
      {...rest}
    >
      <SpriteUse id="edelweiss" />
    </svg>
  );
}

/**
 * The logo's edelweiss redrawn with bolder lines for small spots (vector: public/ornaments/edelweiss-glyph.svg, made by
 * scripts/textures/ornament-vectors.py), painted through a mask in currentColor (.edel-glyph in globals.css).
 */
export function EdelweissGlyph({ className = 'h-4 w-4', ...rest }: HTMLAttributes<HTMLSpanElement>) {
  return <span aria-hidden="true" className={cn('edel-glyph text-ornament', className)} {...rest} />;
}

export default Edelweiss;
