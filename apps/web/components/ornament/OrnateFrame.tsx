import type { ComponentPropsWithoutRef, ElementType, ReactNode } from 'react';
import { cn } from '@/lib/utils';

/**
 * OrnateFrame — the lace panel (satin framed by embroidered lace, see .card in globals.css); the lace has its own
 * corner motifs, so `corners` / `cornerSize` are kept for the call sites but draw nothing now.
 * Use for hero panels, featured content, teacher portraits, certificates, summaries. For dense list
 * cards prefer <Card> (plain thin frame) — flourishes on every row get noisy.
 *
 * <OrnateFrame className="p-6">…</OrnateFrame>
 * <OrnateFrame corners="diagonal" cornerSize="h-6 w-6" as="section" paper>…</OrnateFrame>
 * <OrnateFrame letter>…</OrnateFrame>  (a sheet of cotton writing paper: fine soft grain, lifted shadow — the CTA letter)
 * Props: as, corners 'all'|'diagonal'|'none', cornerSize (classes), paper (parchment fill), letter (letter paper), className.
 */
type OrnateFrameProps<T extends ElementType> = {
  as?: T;
  corners?: 'all' | 'diagonal' | 'none';
  cornerSize?: string;
  paper?: boolean;
  letter?: boolean;
  className?: string;
  children?: ReactNode;
} & Omit<ComponentPropsWithoutRef<T>, 'as' | 'className' | 'children'>;

export default function OrnateFrame<T extends ElementType = 'div'>({
  as,
  corners: _corners, // no effect any more, kept off the DOM
  cornerSize: _cornerSize,
  paper = false,
  letter = false,
  className,
  children,
  ...rest
}: OrnateFrameProps<T>) {
  const Tag: ElementType = as || 'div';
  return (
    <Tag className={cn(letter ? 'letter-paper' : paper ? 'card-paper' : 'card-ornate', 'relative', className)} {...rest}>
      {children}
    </Tag>
  );
}
