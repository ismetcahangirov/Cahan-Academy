/* eslint-disable @next/next/no-img-element -- pre-cut WebP layers of one envelope; next/image would only re-encode them */
import { useTranslations } from 'next-intl';
import { ArrowRight, PhoneCall } from 'lucide-react';
import { Link } from '@/i18n/routing';
import Button from '../ui/Button';
import Reveal from '../ui/Reveal';
import { FALLBACK_CONTACT, telHref, type ContactSettings } from '@/lib/site';

/**
 * CTASection — closing invitation (white .theme-light section, always the last one before the footer): an open
 * burgundy lace envelope with a sheet of white letter paper rising out of it (eyebrow, title, hairline, lead),
 * two actions under it (contact page + phone). Used on the home and about pages.
 * The envelope is two pre-cut layers of one picture (scripts/textures/envelope-lace.py → public/ornaments/envelope/):
 * back.webp behind the sheet, front.webp (the pocket below the V) in front of it. Sizes follow the envelope's width
 * (container query units), so the sheet's text always ends above the pocket. Narrow envelopes move the lead under it.
 * `contact` = the phone from the admin panel (Site details).
 */
export default function CTASection({ contact = FALLBACK_CONTACT }: { contact?: ContactSettings }) {
  const t = useTranslations('home');
  const th = useTranslations('hero');

  return (
    <section aria-labelledby="cta-title" data-footer-light className="cv-auto theme-light paper overflow-x-clip px-4 pb-28 pt-20 sm:px-6 sm:pt-24 lg:px-8">
      <Reveal className="envelope-cta mx-auto">
        <div className="envelope">
          <img src="/ornaments/envelope/back.webp" width={1141} height={1023} alt="" loading="lazy" decoding="async" className="env-back" />
          <div className="env-sheet">
            <div className="env-content">
              <p className="sc env-eyebrow">{t('cta_eyebrow')}</p>
              <h2 id="cta-title" className="script-title env-title">
                {t('cta_title')}
              </h2>
              <span className="env-rule" aria-hidden="true" />
              <p className="env-lead env-lead-in">{t('cta_text')}</p>
            </div>
          </div>
          <img src="/ornaments/envelope/front.webp" width={1141} height={622} alt="" loading="lazy" decoding="async" className="env-front" />
        </div>

        <p className="env-lead env-lead-out">{t('cta_text')}</p>
        <div className="mt-8 flex flex-col items-stretch justify-center gap-3 sm:flex-row sm:items-center">
          <Button as={Link} href="/contact" size="lg" iconAfter={ArrowRight}>
            {th('cta_secondary')}
          </Button>
          <Button as="a" href={telHref(contact.phone)} variant="outline" size="lg" icon={PhoneCall} motif={false}>
            <span className="sr-only">{t('cta_call')}: </span>
            <span className="num">{contact.phone}</span>
          </Button>
        </div>
      </Reveal>
    </section>
  );
}
