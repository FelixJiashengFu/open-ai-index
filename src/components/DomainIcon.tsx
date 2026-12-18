import {
  Atom,
  AudioLines,
  BarChart3,
  BookOpen,
  Bot,
  Brain,
  Cpu,
  Database,
  Eye,
  Joystick,
  Languages,
  Layers,
  Palette,
  ShieldCheck,
  Workflow,
} from 'lucide-react';

const ICON_MAP: Record<
  string,
  React.ComponentType<{ className?: string; 'aria-hidden'?: boolean | 'true' | 'false' }>
> = {
  Brain,
  Cpu,
  Bot,
  Layers,
  BarChart3,
  Eye,
  Palette,
  AudioLines,
  Languages,
  Joystick,
  Workflow,
  ShieldCheck,
  Database,
  Atom,
  BookOpen,
};

export function DomainIcon({ name, className = 'w-4 h-4' }: { name: string; className?: string }) {
  const Icon = ICON_MAP[name] || Brain;
  return <Icon className={className} aria-hidden="true" />;
}
