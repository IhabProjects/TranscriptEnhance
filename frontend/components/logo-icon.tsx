import React from 'react';

interface LogoIconProps {
  className?: string;
  size?: number;
}

export function LogoIcon({ className, size = 32 }: LogoIconProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 100 100"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
    >
      {/* Background circle with gradient */}
      <defs>
        <linearGradient id="logoGradient" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="oklch(0.45 0.15 250)" />
          <stop offset="100%" stopColor="oklch(0.48 0.18 200)" />
        </linearGradient>
      </defs>
      
      {/* Main circle */}
      <circle cx="50" cy="50" r="48" fill="url(#logoGradient)" />
      
      {/* Document outline (old transcript) */}
      <rect
        x="20"
        y="25"
        width="30"
        height="40"
        rx="2"
        fill="none"
        stroke="white"
        strokeWidth="2"
        opacity="0.6"
      />
      
      {/* Lines representing text on old document */}
      <line x1="25" y1="32" x2="45" y2="32" stroke="white" strokeWidth="1.5" opacity="0.6" />
      <line x1="25" y1="38" x2="45" y2="38" stroke="white" strokeWidth="1.5" opacity="0.6" />
      <line x1="25" y1="44" x2="40" y2="44" stroke="white" strokeWidth="1.5" opacity="0.6" />
      <line x1="25" y1="50" x2="45" y2="50" stroke="white" strokeWidth="1.5" opacity="0.6" />
      <line x1="25" y1="56" x2="42" y2="56" stroke="white" strokeWidth="1.5" opacity="0.6" />
      
      {/* Arrow pointing right (transformation) */}
      <path
        d="M 52 45 L 60 50 L 52 55"
        stroke="white"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        fill="none"
      />
      
      {/* Enhanced document (new report with sparkle) */}
      <rect
        x="65"
        y="30"
        width="25"
        height="35"
        rx="2"
        fill="white"
        opacity="0.95"
      />
      
      {/* Chart icon inside new document */}
      <path
        d="M 70 52 L 70 58 M 75 48 L 75 58 M 80 50 L 80 58 M 85 45 L 85 58"
        stroke="oklch(0.45 0.15 250)"
        strokeWidth="2"
        strokeLinecap="round"
      />
      
      {/* Sparkle/star on top right of new document */}
      <path
        d="M 88 35 L 89 37 L 91 38 L 89 39 L 88 41 L 87 39 L 85 38 L 87 37 Z"
        fill="white"
      />
    </svg>
  );
}

export function LogoText({ className }: { className?: string }) {
  return (
    <span className={className}>
      Transcript<span className="font-bold">Enhance</span>
    </span>
  );
}

export function Logo({ className, size }: LogoIconProps) {
  return (
    <div className="flex items-center gap-2">
      <LogoIcon size={size} className={className} />
      <LogoText className="text-xl font-semibold text-foreground" />
    </div>
  );
}
