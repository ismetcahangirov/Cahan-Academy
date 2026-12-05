import { useTranslations } from 'next-intl';
import { ArrowRight, PhoneCall } from 'lucide-react';
import { Link } from '@/i18n/routing';
import OrnateFrame from '../ornament/OrnateFrame';
import ScriptTitle from '../ornament/ScriptTitle';
import WaxSeal from '../ornament/WaxSeal';
import Button from '../ui/Button';
import Reveal from '../ui/Reveal';
import { FALLBACK_CONTACT, telHref, type ContactSettings } from '@/lib/site';

/**
 * CTASection — closing invitation (white .theme-light section, always the last one before the footer): a parchment panel in an ornate frame, ribbon draped over its corner,
 * wax seal, script title, two actions (contact page + phone). Used on the home and about pages.
 * `contact` = the phone from the admin panel (Site details).
 */
export default function CTASection({ contact = FALLBACK_CONTACT }: { contact?: ContactSettings }) {
  const t = useTranslations('home');
  const th = useTranslations('hero');

  return (
    <section aria-labelledby="cta-title" data-footer-light className="cv-auto theme-light paper overflow-x-clip px-4 pb-28 pt-20 sm:px-6 sm:pt-24 lg:px-8">
      <Reveal className="relative mx-auto max-w-4xl">
        <OrnateFrame letter className="relative overflow-hidden px-6 pb-12 pt-14 text-center sm:px-14">
          <WaxSeal size={64} className="mx-auto" />
          <ScriptTitle
            id="cta-title"
            align="center"
            size="section"
            eyebrow={t('cta_eyebrow')}
            title={t('cta_title')}
            lead={t('cta_text')}
            className="mt-4"
          />
          <div className="mt-9 flex flex-col items-stretch justify-center gap-3 sm:flex-row sm:items-center">
            <Button as={Link} href="/contact" size="lg" iconAfter={ArrowRight}>
              {th('cta_secondary')}
            </Button>
            <Button as="a" href={telHref(contact.phone)} variant="outline" size="lg" icon={PhoneCall} motif={false}>
              <span className="sr-only">{t('cta_call')}: </span>
              <span className="num">{contact.phone}</span>
            </Button>
          </div>
        </OrnateFrame>
      </Reveal>
    </section>
  );
}
