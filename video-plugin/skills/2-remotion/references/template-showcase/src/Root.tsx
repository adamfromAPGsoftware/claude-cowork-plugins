import React from 'react';
import { Composition } from 'remotion';

// ── Original components ─────────────────────────────────────────────────────
import { CaptionStyle } from './components/CaptionStyle';
import { ZoomCutDemo } from './components/ZoomCutDemo';
import { GlowingIconPop } from './components/GlowingIconPop';
import { SequentialPillBuild } from './components/SequentialPillBuild';
import { GlassmorphismCard } from './components/GlassmorphismCard';
import { SVGLineTimeline } from './components/SVGLineTimeline';
import { CTAButton } from './components/CTAButton';
import { GlitchTransition } from './components/GlitchTransition';
import { FullscreenTitleCard } from './components/FullscreenTitleCard';
import { WhoIsThisFor } from './components/WhoIsThisFor';
import { FlowchartAnimation } from './components/FlowchartAnimation';
import { TechGridBackground } from './components/TechGridBackground';
import { PhotoSnapshotFlash } from './components/PhotoSnapshotFlash';
import { BRollFrame } from './components/BRollFrame';
import { ScreenshotCallout } from './components/ScreenshotCallout';

// ── AI B-Roll ───────────────────────────────────────────────────────────────
import { AIBrollImage } from './components/AIBrollImage';

// ── Statement / Hook ────────────────────────────────────────────────────────
import { BoldStatement } from './components/BoldStatement';
import { CinematicReveal } from './components/CinematicReveal';
import { TextRevealMask } from './components/TextRevealMask';

// ── Problem / Pain ──────────────────────────────────────────────────────────
import { ProblemAgitateCard } from './components/ProblemAgitateCard';
import { WarningBanner } from './components/WarningBanner';
import { ChaoticText } from './components/ChaoticText';

// ── Comparison ──────────────────────────────────────────────────────────────
import { BeforeAfterSplit } from './components/BeforeAfterSplit';
import { TransformationArrow } from './components/TransformationArrow';
import { ComparisonTable } from './components/ComparisonTable';

// ── Social Proof / Data ──────────────────────────────────────────────────────
import { ProofQuote } from './components/ProofQuote';
import { StatSplitCard } from './components/StatSplitCard';
import { NumberCountUp } from './components/NumberCountUp';
import { ROICalculator } from './components/ROICalculator';
import { MetricCard } from './components/MetricCard';
import { ProgressRing } from './components/ProgressRing';

// ── Lists / Process ──────────────────────────────────────────────────────────
import { ChecklistReveal } from './components/ChecklistReveal';
import { StackedPillsReveal } from './components/StackedPillsReveal';
import { TimelineStep } from './components/TimelineStep';

// ── Brand / Tool ─────────────────────────────────────────────────────────────
import { ToolLogoGrid } from './components/ToolLogoGrid';
import { LowerThirdCaption } from './components/LowerThirdCaption';
import { IconPopoverBubble } from './components/IconPopoverBubble';

// ── Audience / Objection ────────────────────────────────────────────────────
import { SpeechBubble } from './components/SpeechBubble';

// ── Conceptual / AI ──────────────────────────────────────────────────────────
import { AIPulseIcon } from './components/AIPulseIcon';
import { ParagraphReveal } from './components/ParagraphReveal';

// ── CTA / Urgency ────────────────────────────────────────────────────────────
import { CountdownTimer } from './components/CountdownTimer';

// ── Transition ───────────────────────────────────────────────────────────────
import { SplitScreenReveal } from './components/SplitScreenReveal';

const W = 1920;
const H = 1080;
const FPS = 30;

export const Root: React.FC = () => (
  <>

    {/* ── ORIGINAL COMPONENTS (01–15) ─────────────────────────────────── */}

    <Composition id="01-CaptionStyle"
      component={CaptionStyle}
      width={W} height={H} fps={FPS}
      durationInFrames={6 * 28}
    />

    <Composition id="02-ZoomCutDemo"
      component={ZoomCutDemo}
      width={W} height={H} fps={FPS}
      durationInFrames={270}
    />

    <Composition id="03-GlowingIconPop"
      component={GlowingIconPop}
      width={W} height={H} fps={FPS}
      durationInFrames={5 * 60}
    />

    <Composition id="04-SequentialPillBuild"
      component={SequentialPillBuild}
      width={W} height={H} fps={FPS}
      durationInFrames={5 * 18 + 60}
    />

    <Composition id="05-GlassmorphismCard"
      component={GlassmorphismCard}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
    />

    <Composition id="06-SVGLineTimeline"
      component={SVGLineTimeline}
      width={W} height={H} fps={FPS}
      durationInFrames={210}
    />

    <Composition id="07-CTAButton"
      component={CTAButton}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
    />

    <Composition id="08-GlitchTransition"
      component={GlitchTransition}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
    />

    <Composition id="09-FullscreenTitleCard"
      component={FullscreenTitleCard}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
    />

    <Composition id="10-WhoIsThisFor"
      component={WhoIsThisFor}
      width={W} height={H} fps={FPS}
      durationInFrames={220}
    />

    <Composition id="11-FlowchartAnimation"
      component={FlowchartAnimation}
      width={W} height={H} fps={FPS}
      durationInFrames={5 * 22 + 60}
    />

    <Composition id="12-TechGridBackground"
      component={TechGridBackground}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
    />

    <Composition id="13-PhotoSnapshotFlash"
      component={PhotoSnapshotFlash}
      width={W} height={H} fps={FPS}
      durationInFrames={3 * 28 + 60}
    />

    <Composition id="14-BRollFrame"
      component={BRollFrame}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
    />

    <Composition id="15-ScreenshotCallout"
      component={ScreenshotCallout}
      width={W} height={H} fps={FPS}
      durationInFrames={18 + 3 * 22 + 60}
    />

    {/* ── AI B-ROLL ────────────────────────────────────────────────────── */}

    {/* Renders placeholder gradient — in production pass imageSrc={staticFile('broll/...')} */}
    <Composition id="16-AIBrollImage"
      component={AIBrollImage}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{ durationInFrames: 90 }}
    />

    {/* ── STATEMENT / HOOK ─────────────────────────────────────────────── */}

    <Composition id="17-BoldStatement"
      component={BoldStatement}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        line1: 'WHAT CHANGED',
        line2: 'IS AI.',
        highlightWord: 'AI',
      }}
    />

    <Composition id="18-CinematicReveal"
      component={CinematicReveal}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        text: 'EVERYTHING CHANGES\nWHEN YOU GO AI-FIRST.',
        subtext: 'SOFTWARE',
      }}
    />

    <Composition id="19-TextRevealMask"
      component={TextRevealMask}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        line1: 'THE OLD WAY IS DEAD.',
        line2: 'THIS IS WHAT REPLACED IT.',
      }}
    />

    {/* ── PROBLEM / PAIN ───────────────────────────────────────────────── */}

    <Composition id="20-ProblemAgitateCard"
      component={ProblemAgitateCard}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        headline: 'SOUND FAMILIAR?',
        items: [
          'Spending entire days on tasks AI could do in minutes',
          'Losing clients to competitors who move faster',
          'Working harder but the needle barely moves',
        ],
      }}
    />

    {/* OVERLAY — red stripe slides over speaker video */}
    <Composition id="21-WarningBanner-OVERLAY"
      component={WarningBanner}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        headline: 'EVERY MONTH YOU WAIT COSTS YOU MORE.',
        subtext: "Your competitors aren't waiting. They're already automating.",
      }}
    />

    <Composition id="22-ChaoticText"
      component={ChaoticText}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        words: ['MANUAL', 'SLOW', 'EXPENSIVE', 'BROKEN', 'MESSY', 'STRESSFUL', 'OUTDATED'],
        finalLine: 'NOW IT JUST WORKS.',
      }}
    />

    {/* ── COMPARISON ───────────────────────────────────────────────────── */}

    <Composition id="23-BeforeAfterSplit"
      component={BeforeAfterSplit}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        beforeLabel: 'BEFORE',
        beforeSubtext: '3 days manual work',
        afterLabel: 'AFTER',
        afterSubtext: '20 minutes automated',
      }}
    />

    <Composition id="24-TransformationArrow"
      component={TransformationArrow}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        leftLabel: 'OLD WAY',
        leftSubtext: '3 hours/day manually',
        rightLabel: 'NEW WAY',
        rightSubtext: '15 min automated',
      }}
    />

    <Composition id="25-ComparisonTable"
      component={ComparisonTable}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        leftHeader: 'OLD WAY',
        rightHeader: 'AI-FIRST',
        rows: [
          { label: 'Time to complete', left: '3+ hours', right: '15 minutes' },
          { label: 'Error rate', left: 'High', right: 'Near zero' },
          { label: 'Scales with team', left: 'No', right: 'Yes, automatically' },
          { label: 'Monthly cost', left: '$3,000 labour', right: '$200 tools' },
        ],
      }}
    />

    {/* ── SOCIAL PROOF / DATA ──────────────────────────────────────────── */}

    <Composition id="26-ProofQuote"
      component={ProofQuote}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        quote: 'We went from 3 days of manual work to 20 minutes. Completely changed how we operate.',
        name: 'Sarah K., Operations Manager',
        result: 'Saved 16 hrs/week',
      }}
    />

    <Composition id="27-StatSplitCard"
      component={StatSplitCard}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        header: 'THE RESULTS',
        stats: [
          { value: '< 2 HRS', label: 'Time to launch', subtext: 'vs 3 days before' },
          { value: '$0', label: 'Extra staff cost', subtext: 'AI handles it' },
          { value: '100%', label: 'Client retention', subtext: 'since AI-first' },
        ],
      }}
    />

    <Composition id="28-NumberCountUp"
      component={NumberCountUp}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        targetValue: 50000,
        prefix: '$',
        suffix: '',
        label: 'Saved per month',
        context: 'Average across our clients',
      }}
    />

    <Composition id="29-ROICalculator"
      component={ROICalculator}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        inputValue: '$5K',
        inputLabel: 'Monthly investment',
        outputValue: '$50K+',
        outputLabel: 'Revenue generated',
        multiplierLabel: '10x ROI',
      }}
    />

    <Composition id="30-MetricCard"
      component={MetricCard}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        value: '94%',
        label: 'Client Retention Rate',
        trend: 'up' as const,
        trendLabel: '+12% vs last year',
      }}
    />

    <Composition id="31-ProgressRing"
      component={ProgressRing}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        percentage: 94,
        label: 'Client Satisfaction',
        subtext: 'Based on 47 client reviews',
      }}
    />

    {/* ── LISTS / PROCESS ──────────────────────────────────────────────── */}

    <Composition id="32-ChecklistReveal"
      component={ChecklistReveal}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        header: 'WHAT YOU GET:',
        items: [
          'Full competitor intelligence report',
          'Ad copy for 5 angles — ready to launch',
          'Campaign setup + targeting spec',
          'Weekly performance review + iteration',
        ],
      }}
    />

    <Composition id="33-StackedPillsReveal"
      component={StackedPillsReveal}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        header: "WHAT'S INCLUDED",
        pills: [
          { label: 'AI Strategy Session' },
          { label: 'Process Automation Build' },
          { label: 'CRM Integration' },
          { label: 'Staff Training' },
          { label: '30-Day Support' },
        ],
      }}
    />

    <Composition id="34-TimelineStep"
      component={TimelineStep}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        header: 'HOW IT WORKS',
        steps: [
          { title: 'Discovery Call', description: 'Map your current process & identify bottlenecks' },
          { title: 'Build & Automate', description: 'AI agents handle the repetitive work' },
          { title: 'Train & Hand Off', description: 'Your team runs it in 15 min/day' },
        ],
      }}
    />

    {/* ── BRAND / TOOL ─────────────────────────────────────────────────── */}

    <Composition id="35-ToolLogoGrid"
      component={ToolLogoGrid}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        header: 'POWERED BY AI',
        logos: [
          { src: '', label: 'Claude' },
          { src: '', label: 'n8n' },
          { src: '', label: 'Meta' },
          { src: '', label: 'Notion' },
        ],
      }}
    />

    {/* OVERLAY — bottom-left lower third, video plays through */}
    <Composition id="36-LowerThirdCaption-OVERLAY"
      component={LowerThirdCaption}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        name: '{YOUR_NAME}',
        role: 'AI Systems Consultant — {YOUR_COMPANY}',
        tag: 'TOP RATED PLUS',
      }}
    />

    {/* OVERLAY — side positioned, video plays through */}
    <Composition id="37-IconPopoverBubble-OVERLAY"
      component={IconPopoverBubble}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        label: 'Claude',
        descriptor: 'AI model powering automation',
        position: 'right' as const,
      }}
    />

    {/* ── AUDIENCE / OBJECTION ─────────────────────────────────────────── */}

    {/* OVERLAY — renders on top of speaker video, transparent bg */}
    <Composition id="38-SpeechBubble-OVERLAY"
      component={SpeechBubble}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        text: '"But AI can\'t replace the strategic thinking my team does..."',
        attribution: '— Every agency owner (before working with us)',
      }}
    />

    {/* ── CONCEPTUAL / AI ──────────────────────────────────────────────── */}

    <Composition id="39-AIPulseIcon"
      component={AIPulseIcon}
      width={W} height={H} fps={FPS}
      durationInFrames={150}
      defaultProps={{
        label: 'AI ACTIVE',
        subtext: 'Processing 1,247 data points',
        size: 'large' as const,
      }}
    />

    <Composition id="40-ParagraphReveal"
      component={ParagraphReveal}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        header: 'WHAT WE DO',
        text: 'We build AI systems that eliminate the manual work stealing your team\'s time — so you can focus on the work that actually grows your business.',
        highlightPhrases: ['AI systems', 'grows your business'],
      }}
    />

    {/* ── CTA / URGENCY ────────────────────────────────────────────────── */}

    <Composition id="41-CountdownTimer"
      component={CountdownTimer}
      width={W} height={H} fps={FPS}
      durationInFrames={180}
      defaultProps={{
        fromSeconds: 5,
        label: 'BOOK YOUR SPOT NOW',
      }}
    />

    {/* ── TRANSITION ───────────────────────────────────────────────────── */}

    <Composition id="42-SplitScreenReveal"
      component={SplitScreenReveal}
      width={W} height={H} fps={FPS}
      durationInFrames={120}
      defaultProps={{
        leftLabel: 'BEFORE',
        rightLabel: 'AFTER',
      }}
    />

  </>
);
