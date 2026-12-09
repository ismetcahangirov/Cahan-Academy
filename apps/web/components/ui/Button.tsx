import type { ComponentPropsWithoutRef, ElementType, ReactNode } from 'react';
import type { LucideIcon } from 'lucide-react';
import { cn } from '@/lib/utils';
import Spinner from './Spinner';

/**
 * Button — small-caps label on satin framed by embroidered lace (see .btn in globals.css). Server-component friendly.
 *
 * variant:
 *   'primary'  wine satin (white satin on dark and wine surfaces), the main action of a region (one per area)
 *   'outline'  white satin (wine satin on dark and wine surfaces), the secondary action
 *   'ghost'    quiet text button, no lace (toolbar, cancel, icon buttons)
 *   'danger'   destructive: outline look, heavier label
 * Every lace button shows a realistic edelweiss right after its label (CSS ::after); motif={false} hides it.
 * size 'sm'|'md'|'lg'; block; icon / iconAfter (lucide; shown only on ghost and iconOnly buttons, lace buttons
 * carry just the label + edelweiss); iconOnly (pass aria-label); loading; as (e.g. Link from '@/i18n/routing').
 *
 * <Button type="submit" loading={isSubmitting}>{t('send')}</Button>
 * <Button as={Link} href="/courses" variant="outline">{t('all_courses')}</Button>
 * <Button variant="ghost" iconOnly icon={X} aria-label={t('close')} />
 */
type Variant = 'primary' | 'outline' | 'ghost' | 'danger';
type Size = 'sm' | 'md' | 'lg';

type ButtonOwnProps<T extends ElementType> = {
  as?: T;
  variant?: Variant;
  size?: Size;
  block?: boolean;
  icon?: LucideIcon;
  iconAfter?: LucideIcon;
  iconOnly?: boolean;
  motif?: boolean;
  loading?: boolean;
  className?: string;
  children?: ReactNode;
};

export type ButtonProps<T extends ElementType = 'button'> = ButtonOwnProps<T> &
  Omit<ComponentPropsWithoutRef<T>, keyof ButtonOwnProps<T>>;

export function buttonClass({
  variant = 'primary',
  size = 'md',
  block = false,
  iconOnly = false,
  className,
}: {
  variant?: Variant;
  size?: Size;
  block?: boolean;
  iconOnly?: boolean;
  className?: string;
} = {}) {
  return cn('btn', `btn-${variant}`, size !== 'md' && `btn-${size}`, block && 'btn-block', iconOnly && 'btn-icon', className);
}

export default function Button<T extends ElementType = 'button'>({
  as,
  variant = 'primary',
  size = 'md',
  block = false,
  icon: Icon,
  iconAfter: IconAfter,
  iconOnly = false,
  motif,
  loading = false,
  className,
  children,
  ...rest
}: ButtonProps<T>) {
  const Comp: ElementType = as || 'button';
  const isButton = Comp === 'button';
  const { disabled, type, ...props } = rest as { disabled?: boolean; type?: string } & Record<string, unknown>;
  // lace buttons carry only their label and the edelweiss: icons show on icon-only and ghost buttons alone
  const plain = iconOnly || variant === 'ghost';
  const LeadIcon = plain ? Icon : undefined;
  const TrailIcon = variant === 'ghost' && !iconOnly ? IconAfter : undefined;
  const iconSize = size === 'sm' ? 15 : size === 'lg' ? 19 : 17;

  return (
    <Comp
      type={isButton ? type || 'button' : type}
      disabled={isButton ? disabled || loading : undefined}
      aria-disabled={!isButton && (disabled || loading) ? true : undefined}
      aria-busy={loading || undefined}
      className={buttonClass({ variant, size, block, iconOnly, className: cn(motif === false && 'btn-nomotif', className) })}
      {...props}
    >
      {loading ? (
        <Spinner size="sm" color={variant === 'primary' ? 'onAccent' : 'accent'} />
      ) : (
        LeadIcon && <LeadIcon size={iconSize} strokeWidth={1.6} aria-hidden="true" />
      )}
      {!iconOnly && children}
      {TrailIcon && <TrailIcon size={iconSize} strokeWidth={1.6} aria-hidden="true" />}
    </Comp>
  );
}
